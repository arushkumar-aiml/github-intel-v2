# ARCHITECTURE — GitHub Intel

## Stack
FastAPI (Python 3.11+) · SQLAlchemy ORM · SQLite (dev) / Postgres (prod, via `DATABASE_URL`) · Stripe · Anthropic Claude · static HTML/CSS/JS frontend served directly by FastAPI (`StaticFiles`) — no Node build step, matching the rest of the Arush Labs product line.

## Why this shape
The old script was a single 84-line file mixing API calls, scoring, and terminal output. This rebuild separates concerns so the same core logic (GitHub client, scoring) is shared by three surfaces — API, CLI, and (future) any other client — with zero duplicate logic, per the framework's explicit rule.

## File structure
```
github-intel-ai/
├── app/
│   ├── main.py              FastAPI app: wires routers, CORS, DB init, serves frontend
│   ├── core/
│   │   ├── config.py         Settings from env vars (never hardcoded secrets)
│   │   ├── database.py       SQLAlchemy engine/session
│   │   └── security.py       Password hashing + JWT
│   ├── models/models.py      User, ApiKey, Subscription, AnalysisLog
│   ├── schemas/schemas.py    Pydantic request/response models
│   ├── services/
│   │   ├── github_client.py  Token-aware, retry-aware GitHub API client
│   │   ├── scoring.py        Rule-based README/Repository scoring (pure, unit-tested)
│   │   ├── ai_suggestions.py Claude-backed AI Suggestions (Pro/Enterprise)
│   │   └── stripe_service.py Checkout session + webhook handling
│   ├── routers/
│   │   ├── auth.py           Signup / login / me
│   │   ├── analyze.py        /api/analyze/{username}, /api/compare
│   │   └── billing.py        /billing/checkout, /billing/webhook
│   └── deps.py                Auth resolution (JWT or API key), tier gating, rate limiting
├── cli/main.py                Free-tier CLI, reuses app/services — no duplicate logic
├── frontend/                  Product page: index.html, css/style.css, js/main.js
├── tests/test_scoring.py      Real, runnable unit tests for the scoring engine
├── requirements.txt
├── .env.example
└── docs/
```

## Data flow
1. **Web/API**: request → `deps.get_current_user` resolves identity from `Authorization: Bearer <jwt>` or `X-API-Key` → `routers/analyze.py` calls `github_client` + `scoring` (+ `ai_suggestions` if entitled) → `deps.check_and_log_rate_limit` enforces the tier's daily cap and logs the request → response.
2. **CLI**: same `github_client`/`scoring` modules imported directly, no HTTP hop, no auth (local free-tier use). Optional `GITHUB_TOKEN` env var for a higher rate limit.
3. **Billing**: `/billing/checkout` creates a Stripe Checkout Session; Stripe calls `/billing/webhook` on subscription events, which updates the user's `tier` in the DB. The frontend never sets a user's tier directly — only the verified webhook does.

## Auth model
Two credential types, both accepted by every protected endpoint:
- **JWT** (`Authorization: Bearer`) — for the web dashboard/frontend session
- **API key** (`X-API-Key`) — issued at signup, meant for programmatic/CLI use

## Rate limiting
Implemented via `AnalysisLog` rows (one per request) counted over a rolling 24h window per user, compared against `TIER_LIMITS`. **Known gap**: anonymous (unauthenticated) free-tier usage is currently bucketed globally rather than per-IP — see `docs/PHASE.md` for the follow-up (needs `request.client.host` plus a proxy-aware IP resolution if deployed behind a load balancer).

## Deployment shape (target)
- Backend: any ASGI host (Render, Railway, Fly.io, or a VM behind `uvicorn`/`gunicorn`)
- Database: managed Postgres in production (SQLite is dev-only — no concurrent-write safety)
- Frontend: served by the same FastAPI app (`StaticFiles` mount) — no separate static host needed
- Stripe webhook endpoint must be publicly reachable at `<deployed-url>/billing/webhook` and registered in the Stripe dashboard

## What I could verify in this environment vs. what needs your machine
This sandbox has no network access, so I could not `pip install` FastAPI/SQLAlchemy/Stripe/Anthropic or run the server end-to-end. What I *did* verify here:
- Every `.py` file compiles (`python -m py_compile`) — no syntax errors
- The scoring engine (`app/services/scoring.py`) is pure Python with no external dependencies — its unit tests (`tests/test_scoring.py`) actually ran in this sandbox and passed (6/6)

What needs to run on your machine (Phase 5, see PHASE.md): `pip install -r requirements.txt`, `uvicorn app.main:app --reload`, and a real end-to-end smoke test with real API keys.
