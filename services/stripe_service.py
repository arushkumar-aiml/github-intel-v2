"""
Stripe billing — checkout session creation and webhook handling.
Requires STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, and price IDs for Pro/Enterprise
to be set (see .env.example). Never hardcode keys.
"""
from __future__ import annotations

from app.core.config import get_settings

settings = get_settings()

PLAN_TO_PRICE_ENV = {
    "pro": "STRIPE_PRICE_ID_PRO",
    "enterprise": "STRIPE_PRICE_ID_ENTERPRISE",
}


class BillingNotConfigured(Exception):
    pass


def _get_stripe():
    if not settings.STRIPE_SECRET_KEY:
        raise BillingNotConfigured("STRIPE_SECRET_KEY is not configured on the server.")
    try:
        import stripe
    except ImportError as exc:
        raise BillingNotConfigured("stripe package not installed.") from exc
    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe


def create_checkout_session(user_email: str, user_id: str, plan: str) -> str:
    """Returns a Stripe-hosted checkout URL for the given plan."""
    if plan not in ("pro", "enterprise"):
        raise ValueError(f"Unknown plan: {plan}")

    price_id = settings.STRIPE_PRICE_ID_PRO if plan == "pro" else settings.STRIPE_PRICE_ID_ENTERPRISE
    if not price_id:
        raise BillingNotConfigured(f"No Stripe price ID configured for plan '{plan}'.")

    stripe = _get_stripe()
    session = stripe.checkout.Session.create(
        mode="subscription",
        customer_email=user_email,
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=f"{settings.FRONTEND_URL}/billing/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.FRONTEND_URL}/billing/cancelled",
        client_reference_id=user_id,
        metadata={"user_id": user_id, "plan": plan},
    )
    return session.url


def verify_and_parse_webhook(payload: bytes, sig_header: str) -> dict:
    """Verifies the Stripe webhook signature and returns the parsed event. Raises on invalid signature."""
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise BillingNotConfigured("STRIPE_WEBHOOK_SECRET is not configured on the server.")
    stripe = _get_stripe()
    return stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)


def tier_for_price_id(price_id: str) -> str | None:
    if price_id == settings.STRIPE_PRICE_ID_PRO:
        return "pro"
    if price_id == settings.STRIPE_PRICE_ID_ENTERPRISE:
        return "enterprise"
    return None
