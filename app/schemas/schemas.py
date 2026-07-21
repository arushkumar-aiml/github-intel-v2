"""Pydantic request/response schemas."""
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ---------- Auth ----------

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    api_key: str
    tier: str


class MeResponse(BaseModel):
    email: EmailStr
    tier: str
    api_key: str
    daily_limit: int
    used_today: int


# ---------- Analysis ----------

class RepoSummary(BaseModel):
    name: str
    stars: int
    forks: int
    open_issues: int
    language: Optional[str] = None
    has_readme_signal: bool = False


class ScoreBreakdown(BaseModel):
    total: int
    label: str
    factors: dict[str, int]


class ProfileAnalysis(BaseModel):
    username: str
    name: Optional[str] = None
    followers: int
    following: int
    public_repos: int
    account_age_days: int
    profile_url: str
    top_repos: list[RepoSummary]
    repository_score: ScoreBreakdown
    readme_score: Optional[ScoreBreakdown] = None
    ai_suggestions: Optional[list[str]] = None
    tier_used: str


class CompareRequest(BaseModel):
    user_a: str
    user_b: str


class CompareResponse(BaseModel):
    user_a: ProfileAnalysis
    user_b: ProfileAnalysis
    verdict: str


# ---------- Billing ----------

class CheckoutRequest(BaseModel):
    plan: str  # e.g. "pro" or "business"


class CheckoutResponse(BaseModel):
    checkout_url: str
