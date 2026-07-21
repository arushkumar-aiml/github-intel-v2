# PRD — GitHub Intel

## What this is
An AI-powered GitHub profile and repository analyzer, sold as a tiered SaaS product under Arush Labs. Originally a 84-line unauthenticated CLI script; rebuilt in this pass into a real web product per the Repository Completion Framework.

## Problem it solves
Developers and hiring managers want a fast, honest read on a GitHub profile/repo: is the README good, is the repo healthy, what would make it better. Existing tools either require heavy setup or produce vague/black-box scores.

## Users
- **Individual developers** — check/improve their own profile before job hunting (Free/Pro)
- **Recruiters/hiring managers** — quickly assess a candidate's public GitHub presence (Pro)
- **Teams/orgs** — bulk analysis, higher limits, API access (Enterprise)

## Feature scope (this pass)

| Feature | Tier | Status |
|---|---|---|
| Profile Analysis (followers, repos, account age) | Free+ | ✅ Built |
| Repository Score (0-100, rule-based, explainable) | Free+ | ✅ Built, unit-tested |
| README Score (0-100, rule-based, explainable) | Free+ | ✅ Built, unit-tested |
| Compare two users | Free+ | ✅ Built |
| AI Suggestions (Claude-generated) | Pro+ | ✅ Built, requires `ANTHROPIC_API_KEY` |
| API key access | Free+ | ✅ Built (issued on signup) |
| CLI tool | Free | ✅ Built (refactored, shares scoring/client code with the API) |
| Billing (Stripe checkout + webhook) | Pro/Enterprise | ✅ Built, requires Stripe keys |
| Per-tier daily rate limiting | All | ✅ Built (DB-logged, not yet IP-aware for anonymous users — see PHASE.md) |
| Username Checker merge | — | ❌ Not done — that repo's code was never provided |
| Deep Commit Analysis (beyond last 10 public events) | — | ❌ Not built — would need GraphQL API + auth scopes beyond what's justified for v1 |
| Contribution graph / heatmap | — | ❌ Not built — same reason |
| Web dashboard for account/API-key management | — | ❌ Not built — `/auth/me` endpoint exists, no UI yet |

## Pricing (as specified)
- **Free** — $0, 20 analyses/day, no AI Suggestions
- **Pro** — $15/month, 1,000 analyses/day, AI Suggestions unlocked
- **Enterprise** — $49/month, 100,000 analyses/day, AI Suggestions unlocked

## Explicit non-goals for this pass
- Private repository access (public API data only — matches the original tool's disclaimer)
- Team/org accounts with multiple seats (single-user accounts only for now)
- Mobile app

## Source of truth for facts used here
See `docs/MEMORY.md`.
