"""Signup / login / current-user endpoints."""
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.deps import get_current_user, require_user, TIER_LIMITS
from app.models.models import User, ApiKey, AnalysisLog
from app.schemas.schemas import SignupRequest, LoginRequest, TokenResponse, MeResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "An account with this email already exists.")

    user = User(email=payload.email, hashed_password=hash_password(payload.password))
    db.add(user)
    db.flush()  # get user.id before commit

    api_key = ApiKey(user_id=user.id)
    db.add(api_key)
    db.commit()
    db.refresh(user)
    db.refresh(api_key)

    token = create_access_token(subject=user.id)
    return TokenResponse(access_token=token, api_key=api_key.key, tier=user.tier.value)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")

    api_key = user.api_keys[0] if user.api_keys else ApiKey(user_id=user.id)
    if not user.api_keys:
        db.add(api_key)
        db.commit()
        db.refresh(api_key)

    token = create_access_token(subject=user.id)
    return TokenResponse(access_token=token, api_key=api_key.key, tier=user.tier.value)


@router.get("/me", response_model=MeResponse)
def me(user: User = Depends(require_user), db: Session = Depends(get_db)):
    since = datetime.now(timezone.utc) - timedelta(days=1)
    used_today = (
        db.query(AnalysisLog)
        .filter(AnalysisLog.user_id == user.id, AnalysisLog.created_at >= since)
        .count()
    )
    api_key = user.api_keys[0].key if user.api_keys else ""
    return MeResponse(
        email=user.email,
        tier=user.tier.value,
        api_key=api_key,
        daily_limit=TIER_LIMITS.get(user.tier, 20),
        used_today=used_today,
    )
