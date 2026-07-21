"""Unit tests for the rule-based scoring engine. No network calls — pure logic."""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.scoring import score_readme, score_repository


def test_empty_readme_scores_zero():
    result = score_readme(None)
    assert result["total"] == 0
    assert result["label"] == "Missing"

    result2 = score_readme("   ")
    assert result2["total"] == 0


def test_good_readme_scores_high():
    readme = """# My Project

    A longer description of what this project does and why it matters, well past
    a hundred characters so the description factor kicks in properly here.

    ## Installation
    pip install my-project

    ## Usage
    Run `my-project --help` to get started. See https://example.com for docs.

    ## Features
    - Fast
    - Simple

    ## Contributing
    Pull requests welcome!

    ## License
    MIT
    """
    result = score_readme(readme)
    assert result["total"] >= 80, result
    assert result["label"] in ("Excellent", "Strong")


def test_minimal_readme_scores_low():
    result = score_readme("# Title only")
    assert result["total"] < 40


def test_repository_score_rewards_real_signals():
    good_repo = {
        "stargazers_count": 500,
        "forks_count": 100,
        "open_issues_count": 5,
        "description": "A great tool",
        "topics": ["python", "cli"],
        "license": {"key": "mit"},
        "archived": False,
    }
    result = score_repository(good_repo, readme_score_total=90)
    assert result["total"] >= 70, result

    bare_repo = {
        "stargazers_count": 0,
        "forks_count": 0,
        "open_issues_count": 0,
        "description": None,
        "topics": [],
        "license": None,
        "archived": False,
    }
    bare_result = score_repository(bare_repo, readme_score_total=0)
    assert bare_result["total"] < result["total"]


def test_archived_repo_penalized():
    base = {
        "stargazers_count": 10, "forks_count": 2, "open_issues_count": 1,
        "description": "x", "topics": ["x"], "license": {"key": "mit"}, "archived": False,
    }
    archived = dict(base, archived=True)
    assert score_repository(archived)["total"] < score_repository(base)["total"]


def test_score_is_always_bounded():
    extreme_repo = {
        "stargazers_count": 999999, "forks_count": 999999, "open_issues_count": 0,
        "description": "x", "topics": ["x"], "license": {"key": "mit"}, "archived": False,
    }
    result = score_repository(extreme_repo, readme_score_total=100)
    assert 0 <= result["total"] <= 100


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-v"]))
