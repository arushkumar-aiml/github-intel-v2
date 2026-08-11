"""Compatibility import for NVIDIA Nemotron suggestions."""
from services.ai_suggestions import AISuggestionsUnavailable, generate_suggestions

__all__ = ["AISuggestionsUnavailable", "generate_suggestions"]
