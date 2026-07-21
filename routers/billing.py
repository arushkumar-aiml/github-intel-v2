"""Stripe checkout + webhook endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import require_user
from app.models.models import User, Subscription, Tier
from app.schemas.schemas import CheckoutRequest, CheckoutResponse
from app.services.stripe_service import (
    create_checkout_session,
    verify_and_parse_webhook,
    tier_for_price_id,
    BillingNotConfigured,
)

router = APIRouter(prefix="/billing", tags=["billing"])


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(payload: CheckoutRequest, user: User = Depends(require_user)):
    try:
        url = create_checkout_session(user.email, user.id, payload.plan)
    except BillingNotConfigured as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc))
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return CheckoutResponse(checkout_url=url)


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = verify_and_parse_webhook(payload, sig_header)
    except BillingNotConfigured as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(exc))
    except Exception:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid webhook signature.")

    event_type = event["type"]
    data = event["data"]["object"]

    if event_type in ("customer.subscription.created", "customer.subscription.updated"):
        user_id = data.get("metadata", {}).get("user_id") or data.get("client_reference_id")
        price_id = data["items"]["data"][0]["price"]["id"] if data.get("items", {}).get("data") else None
        status_str = data.get("status")

        user = db.query(User).filter(User.id == user_id).first() if user_id else None
        if user and price_id:
            new_tier = tier_for_price_id(price_id)
            if new_tier and status_str == "active":
                user.tier = Tier(new_tier)
            sub = user.subscription or Subscription(user_id=user.id)
            sub.stripe_subscription_id = data.get("id")
            sub.stripe_price_id = price_id
            sub.status = status_str
            db.add(sub)
            db.add(user)
            db.commit()

    elif event_type == "customer.subscription.deleted":
        user_id = data.get("metadata", {}).get("user_id")
        user = db.query(User).filter(User.id == user_id).first() if user_id else None
        if user:
            user.tier = Tier.free
            if user.subscription:
                user.subscription.status = "canceled"
            db.add(user)
            db.commit()

    return {"received": True}
