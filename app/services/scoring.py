"""Compatibility import for the shared scoring module."""
from services.scoring import score_readme, score_repository

__all__ = ["score_readme", "score_repository"]
