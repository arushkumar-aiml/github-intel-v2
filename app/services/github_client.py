"""Compatibility import for the GitHub API client."""
from services.github_client import GitHubAPIError, GitHubClient, account_age_days

__all__ = ["GitHubAPIError", "GitHubClient", "account_age_days"]
