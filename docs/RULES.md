# RULES — GitHub Intel

1. **No duplicate logic.** GitHub API calls live only in `app/services/github_client.py`; scoring logic lives only in `app/services/scoring.py`. The API router and the CLI both import these — neither reimplements them. Any new consumer (future web dashboard, mobile app, etc.) must do the same.
2. **Never fake AI output.** If `ANTHROPIC_API_KEY` isn't configured, `ai_suggestions.py` raises `AISuggestionsUnavailable` — callers must show an honest "not configured" state, never fabricated suggestions.
3. **Never fake billing state.** A user's `tier` is only ever changed by a verified Stripe webhook event (`app/routers/billing.py`) — never set directly by a frontend request or an unauthenticated call.
4. **Secrets never hardcoded.** Everything sensitive (GitHub token, Anthropic key, Stripe keys, JWT secret) comes from environment variables via `app/core/config.py`. `.env` is gitignored; `.env.example` documents the shape with empty values.
5. **Every GitHub API call must handle rate limits and failures explicitly** — no bare `requests.get()` calls outside `github_client.py`; no silently swallowed exceptions that could crash a request.
6. **Rule-based scores are never called "AI."** `README Score` / `Repository Score` are explainable heuristics (see `scoring.py` factors) — kept clearly distinct from the LLM-backed `AI Suggestions` feature so the product never overstates what's actually AI-generated.
7. **Pure logic gets real unit tests.** `scoring.py` has no external dependencies and must stay that way so `tests/test_scoring.py` can run without network access or mocks.
8. **CLI and API must never drift.** If scoring or GitHub-fetching behavior changes, it changes once in `app/services/` — both surfaces pick it up automatically.
9. **Update the doc set** (PRD, ARCHITECTURE, MEMORY, RULES, DESIGN, PHASE, README) after every major change to this repo — not optional, per the Repository Completion Framework.
10. **Don't mark this repo COMPLETE in PHASE.md** until: all bugs fixed, docs updated, a real `pip install` + `uvicorn` run succeeds on an actual machine with network access, and the portfolio card is generated. See PHASE.md for exactly what's still open.
