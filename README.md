# GitHub Intel

AI-powered GitHub profile & repository analyzer — an Arush Labs product.

Repository health scoring, README scoring, and Claude-powered improvement suggestions, available as a web app, a REST API, and a CLI tool.

## Stack

FastAPI (Python) backend · SQLite/Postgres via SQLAlchemy · Stripe billing · Anthropic Claude for AI Suggestions · static HTML/CSS/JS frontend (no build step).

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in real values — see below
uvicorn app.main:app --reload
```

Open http://localhost:8000 — the frontend and API are served from the same app.

### Required environment variables (see `.env.example`)

| Variable | Needed for | Notes |
|---|---|---|
| `SECRET_KEY` | Auth (JWT signing) | Any long random string |
| `GITHUB_TOKEN` | Higher API rate limit | Optional but strongly recommended — 60/hr → 5,000/hr |
| `ANTHROPIC_API_KEY` | AI Suggestions (Pro/Enterprise) | Without it, AI Suggestions returns an honest "not configured" message instead of fake output |
| `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_ID_PRO`, `STRIPE_PRICE_ID_ENTERPRISE` | Billing | Without these, checkout returns a clear 503, never a silent failure |

## CLI usage

```bash
python -m cli.main
```

Free tier, works offline of the web app — same GitHub client and scoring logic as the API (no duplicate code).

## Tests

```bash
pytest tests/ -v
```

Scoring logic (`app/services/scoring.py`) is pure and fully covered — no network calls needed to run these.

## Project docs

| File | Covers |
|---|---|
| [`docs/PRD.md`](docs/PRD.md) | What this product is, feature scope, tiers |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Backend structure, data flow, deployment shape |
| [`docs/MEMORY.md`](docs/MEMORY.md) | Real facts/decisions locked in for this repo |
| [`docs/RULES.md`](docs/RULES.md) | Engineering rules for this repo |
| [`docs/DESIGN.md`](docs/DESIGN.md) | Frontend design system |
| [`docs/PHASE.md`](docs/PHASE.md) | Build status, what's verified vs. pending |
| [`docs/PHASE1-COMPLETION-REPORT.md`](docs/PHASE1-COMPLETION-REPORT.md) | Original analysis before this rebuild |

## Status

See `docs/PHASE.md` — this repo is mid-build, not yet deployed. Read it before assuming anything here is live in production.

---

<p align="center">
  <sub>Powered by <strong>Arush Labs</strong></sub>
</p>
