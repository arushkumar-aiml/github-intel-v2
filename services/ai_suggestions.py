"""NVIDIA NIM / Nemotron-backed suggestions for GitHub profiles."""
from __future__ import annotations

import json

import requests

from app.core.config import get_settings

settings = get_settings()
NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


class AISuggestionsUnavailable(Exception):
    """Raised when NVIDIA NIM cannot return a usable review."""


def generate_suggestions(profile: dict, top_repo: dict | None, repo_score: dict | None) -> list[str]:
    """Return 3–5 specific suggestions from NVIDIA Nemotron, never fabricated text."""
    if not settings.NVIDIA_API_KEY:
        raise AISuggestionsUnavailable("NVIDIA_API_KEY is not configured on the server.")

    context = {
        "username": profile.get("login"),
        "bio": profile.get("bio"),
        "public_repos": profile.get("public_repos"),
        "followers": profile.get("followers"),
        "top_repo_name": (top_repo or {}).get("name"),
        "top_repo_description": (top_repo or {}).get("description"),
        "top_repo_stars": (top_repo or {}).get("stargazers_count"),
        "top_repo_score": (repo_score or {}).get("total"),
        "top_repo_score_factors": (repo_score or {}).get("factors"),
    }
    prompt = (
        "You are an expert GitHub reviewer. Review the profile data below and return "
        "3 to 5 concise, concrete improvement suggestions as a JSON array of strings. "
        "Only make claims supported by the data. Return JSON only.\n\n"
        f"Profile data:\n{json.dumps(context, indent=2)}"
    )
    try:
        response = requests.post(
            NVIDIA_URL,
            headers={"Authorization": f"Bearer {settings.NVIDIA_API_KEY}", "Content-Type": "application/json"},
            json={
                "model": settings.NVIDIA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 500,
                "temperature": 0.35,
            },
            timeout=25,
        )
    except requests.RequestException as exc:
        raise AISuggestionsUnavailable(f"Could not reach NVIDIA NIM: {exc}") from exc

    if response.status_code != 200:
        raise AISuggestionsUnavailable(f"NVIDIA NIM API error ({response.status_code}): {response.text[:200]}")
    try:
        content = response.json()["choices"][0]["message"]["content"].strip()
    except (ValueError, KeyError, IndexError) as exc:
        raise AISuggestionsUnavailable("Unexpected response shape from NVIDIA NIM.") from exc

    if content.startswith("```"):
        content = content.strip("`").removeprefix("json").strip()
    try:
        suggestions = json.loads(content)
        if isinstance(suggestions, list):
            return [str(item) for item in suggestions][:5]
    except json.JSONDecodeError:
        pass
    lines = [line.strip("-• ").strip() for line in content.splitlines() if line.strip()]
    return lines[:5] if lines else ["NVIDIA returned an empty review. Please try again."]
