"""Core product endpoints: profile analysis and comparison."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user, check_and_log_rate_limit, require_ai_entitlement
from app.models.models import User
from app.schemas.schemas import ProfileAnalysis, RepoSummary, ScoreBreakdown, CompareRequest, CompareResponse
from app.services.github_client import GitHubClient, GitHubAPIError, account_age_days
from app.services import scoring
from app.services.ai_suggestions import generate_suggestions, AISuggestionsUnavailable
from fastapi import HTTPException, status

router = APIRouter(prefix="/api", tags=["analyze"])


def _analyze_username(username: str, db: Session, user: User | None, want_ai: bool) -> ProfileAnalysis:
    client = GitHubClient()

    try:
        profile = client.get_profile(username)
        repos = client.get_repos(username)
    except GitHubAPIError as exc:
        code = exc.status_code or 502
        raise HTTPException(status_code=code if code in (403, 404, 429) else 502, detail=str(exc))

    top_repos_raw = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:5]
    top_repo_summaries = [
        RepoSummary(
            name=r["name"],
            stars=r.get("stargazers_count", 0),
            forks=r.get("forks_count", 0),
            open_issues=r.get("open_issues_count", 0),
            language=r.get("language"),
            has_readme_signal=bool(r.get("description")),
        )
        for r in top_repos_raw
    ]

    readme_score = None
    repo_score = None
    if top_repos_raw:
        top = top_repos_raw[0]
        readme_text = client.get_readme(username, top["name"])
        readme_result = scoring.score_readme(readme_text)
        readme_score = ScoreBreakdown(**readme_result)
        repo_result = scoring.score_repository(top, readme_score_total=readme_result["total"])
        repo_score = ScoreBreakdown(**repo_result)
    else:
        repo_score = ScoreBreakdown(total=0, label="Missing", factors={"no_repos": 0})

    ai_suggestions = None
    if want_ai:
        require_ai_entitlement(user)
        try:
            ai_suggestions = generate_suggestions(
                profile, top_repos_raw[0] if top_repos_raw else None,
                repo_score.model_dump() if repo_score else None,
            )
        except AISuggestionsUnavailable as exc:
            ai_suggestions = [f"AI Suggestions unavailable: {exc}"]

    check_and_log_rate_limit(db, user, username, used_ai=bool(want_ai))

    return ProfileAnalysis(
        username=profile.get("login", username),
        name=profile.get("name"),
        followers=profile.get("followers", 0),
        following=profile.get("following", 0),
        public_repos=profile.get("public_repos", 0),
        account_age_days=account_age_days(profile["created_at"]),
        profile_url=profile.get("html_url", f"https://github.com/{username}"),
        top_repos=top_repo_summaries,
        repository_score=repo_score,
        readme_score=readme_score,
        ai_suggestions=ai_suggestions,
        tier_used=(user.tier.value if user else "free"),
    )


@router.get("/analyze/{username}", response_model=ProfileAnalysis)
def analyze_profile(
    username: str,
    ai: bool = False,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    return _analyze_username(username, db, user, want_ai=ai)


@router.post("/compare", response_model=CompareResponse)
def compare_profiles(
    payload: CompareRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    a = _analyze_username(payload.user_a, db, user, want_ai=False)
    b = _analyze_username(payload.user_b, db, user, want_ai=False)

    a_total = a.repository_score.total + (a.readme_score.total if a.readme_score else 0)
    b_total = b.repository_score.total + (b.readme_score.total if b.readme_score else 0)
    if a_total > b_total:
        verdict = f"{a.username} has the stronger top repository overall."
    elif b_total > a_total:
        verdict = f"{b.username} has the stronger top repository overall."
    else:
        verdict = "Both profiles score evenly on their top repository."

    return CompareResponse(user_a=a, user_b=b, verdict=verdict)
