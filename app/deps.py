"""Shared FastAPI dependencies: auth, rate limiting, entitlements."""
from datetime import datetime, timezone, timedelta

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.models import User, ApiKey, AnalysisLog, Tier

# Daily analysis limits per tier. -1 means unlimited.
TIER_LIMITS: dict[Tier, int] = {
    Tier.free: 20,
    Tier.pro: 500,
    Tier.business: -1,
}


def get_current_user(
    authorization: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    """
    Resolves the current user from either a Bearer JWT (Authorization header)
    or an API key (X-API-Key header). Returns None if neither is present or
    valid — callers that require auth should use `require_user` instead.
    """
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1]
        user_id = decode_access_token(token)
        if user_id:
            user = db.query(User).filter(User.id == int(user_id)).first()
            if user:
                return user

    if x_api_key:
        api_key = db.query(ApiKey).filter(ApiKey.key == x_api_key).first()
        if api_key:
            return api_key.user

    return None


def require_user(user: User | None = Depends(get_current_user)) -> User:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a Bearer token or X-API-Key header.",
        )
    return user


def require_ai_entitlement(user: User | None) -> None:
    """Raises 403 if the user's tier does not include AI-powered suggestions."""
    if user is None or user.tier == Tier.free:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="AI suggestions require a Pro or Business plan.",
        )


def check_and_log_rate_limit(db: Session, user: User | None, username: str, used_ai: bool = False) -> None:
    """
    Enforces the daily analysis limit for the current user's tier (or the
    anonymous/free limit if unauthenticated), then logs the analysis.
    """
    tier = user.tier if user else Tier.free
    limit = TIER_LIMITS.get(tier, 20)

    if limit != -1:
        since = datetime.now(timezone.utc) - timedelta(days=1)
        query = db.query(AnalysisLog).filter(AnalysisLog.created_at >= since)
        query = query.filter(AnalysisLog.user_id == user.id) if user else query.filter(AnalysisLog.user_id.is_(None))
        used_today = query.count()

        if used_today >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily analysis limit reached ({limit}/day for your tier).",
            )

    log = AnalysisLog(user_id=user.id if user else None, target_username=username, used_ai=used_ai)
    db.add(log)
    db.commit()
