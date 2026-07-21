"""
GitHub API client — token-aware, retry-aware, and safe against the failure modes
that would crash the original single-file script (rate limits, missing keys,
timeouts, malformed event payloads).
"""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

import requests

from app.core.config import get_settings

settings = get_settings()
BASE_URL = "https://api.github.com"


class GitHubAPIError(Exception):
    """Raised for any unrecoverable GitHub API failure — callers show a clean message, never crash."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class GitHubClient:
    def __init__(self, token: str | None = None, timeout: int = 10, max_retries: int = 2):
        self.token = token or settings.GITHUB_TOKEN
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self.session.headers.update(headers)

    def _get(self, path: str, params: dict | None = None) -> Any:
        url = f"{BASE_URL}{path}"
        last_error: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                resp = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                last_error = exc
                time.sleep(0.5 * (attempt + 1))
                continue

            if resp.status_code == 200:
                return resp.json()

            if resp.status_code == 404:
                raise GitHubAPIError("GitHub user or resource not found.", status_code=404)

            if resp.status_code in (403, 429):
                remaining = resp.headers.get("X-RateLimit-Remaining")
                if remaining == "0":
                    reset = resp.headers.get("X-RateLimit-Reset")
                    reset_msg = ""
                    if reset:
                        reset_dt = datetime.fromtimestamp(int(reset), tz=timezone.utc)
                        reset_msg = f" Resets at {reset_dt.strftime('%H:%M UTC')}."
                    raise GitHubAPIError(
                        "GitHub API rate limit reached." + reset_msg
                        + (" Add a GITHUB_TOKEN to raise the limit from 60/hr to 5,000/hr."
                           if not self.token else ""),
                        status_code=403,
                    )
                raise GitHubAPIError("GitHub API request forbidden.", status_code=resp.status_code)

            # 5xx — retry
            if 500 <= resp.status_code < 600 and attempt < self.max_retries:
                time.sleep(0.5 * (attempt + 1))
                continue

            raise GitHubAPIError(f"GitHub API error ({resp.status_code}).", status_code=resp.status_code)

        raise GitHubAPIError(f"Network error contacting GitHub: {last_error}")

    def get_profile(self, username: str) -> dict:
        return self._get(f"/users/{username}")

    def get_repos(self, username: str, per_page: int = 100) -> list[dict]:
        repos: list[dict] = []
        page = 1
        while True:
            batch = self._get(f"/users/{username}/repos", params={"per_page": per_page, "page": page, "sort": "updated"})
            if not batch:
                break
            repos.extend(batch)
            if len(batch) < per_page or page >= 5:  # cap at 500 repos to keep this bounded
                break
            page += 1
        return repos

    def get_public_events(self, username: str, per_page: int = 10) -> list[dict]:
        events = self._get(f"/users/{username}/events/public", params={"per_page": per_page})
        # Defensive: some event types don't carry a usable 'repo' key
        return [e for e in events if isinstance(e, dict) and e.get("repo", {}).get("name")]

    def get_readme(self, owner: str, repo: str) -> str | None:
        try:
            data = self._get(f"/repos/{owner}/{repo}/readme")
        except GitHubAPIError:
            return None
        import base64
        content = data.get("content")
        if not content:
            return None
        try:
            return base64.b64decode(content).decode("utf-8", errors="replace")
        except Exception:
            return None


def account_age_days(created_at: str) -> int:
    dt = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - dt).days
