"""
Repository Score and README Score — transparent, rule-based heuristics.
Deliberately NOT called "AI" anywhere: these are honest, explainable rules,
separate from the LLM-backed "AI Suggestions" feature in ai_suggestions.py.
Pure functions, no network calls — fully unit-testable (see tests/test_scoring.py).
"""
from __future__ import annotations


def score_readme(readme_text: str | None) -> dict:
    """Score a README on 0-100 based on presence of common high-value sections."""
    if not readme_text or not readme_text.strip():
        return {"total": 0, "label": "Missing", "factors": {"exists": 0}}

    text = readme_text.lower()
    factors = {
        "has_title": 10 if text.lstrip().startswith("#") else 0,
        "has_description": 10 if len(readme_text.strip()) > 100 else 5,
        "has_installation": 15 if any(k in text for k in ["install", "setup", "getting started"]) else 0,
        "has_usage": 15 if any(k in text for k in ["usage", "example", "how to use"]) else 0,
        "has_features": 10 if any(k in text for k in ["feature", "what it does"]) else 0,
        "has_license_mention": 10 if "license" in text else 0,
        "has_contributing": 10 if any(k in text for k in ["contribut", "pull request"]) else 0,
        "has_badges_or_links": 10 if ("http://" in text or "https://" in text) else 0,
        "length_healthy": 10 if 300 <= len(readme_text) <= 15000 else 5,
    }
    total = min(100, sum(factors.values()))
    label = _label_for(total)
    return {"total": total, "label": label, "factors": factors}


def score_repository(repo: dict, readme_score_total: int | None = None) -> dict:
    """Score a single repository 0-100 on health signals available from the GitHub API."""
    stars = repo.get("stargazers_count", 0) or 0
    forks = repo.get("forks_count", 0) or 0
    open_issues = repo.get("open_issues_count", 0) or 0
    has_description = bool(repo.get("description"))
    has_topics = bool(repo.get("topics"))
    has_license = bool(repo.get("license"))
    archived = bool(repo.get("archived"))

    factors = {
        "has_description": 10 if has_description else 0,
        "has_topics": 10 if has_topics else 0,
        "has_license": 15 if has_license else 0,
        "popularity": min(20, stars // 5 + forks // 10),
        "not_archived": 10 if not archived else 0,
        "issue_hygiene": 10 if open_issues < 50 else (5 if open_issues < 200 else 0),
        "readme_quality": round((readme_score_total or 0) * 0.25) if readme_score_total is not None else 0,
    }
    total = min(100, sum(factors.values()))
    label = _label_for(total)
    return {"total": total, "label": label, "factors": factors}


def _label_for(total: int) -> str:
    if total >= 80:
        return "Excellent"
    if total >= 60:
        return "Strong"
    if total >= 40:
        return "Needs work"
    if total >= 15:
        return "Weak"
    return "Missing"
