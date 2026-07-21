# MEMORY — GitHub Intel

Decisions and real facts locked in for this repo. Treat as ground truth for future work here.

## Origin
Started as `arushkumar-aiml/GitHub-Intel-AI` — an 84-line single-file Python CLI script (`main.py`) using unauthenticated GitHub REST calls + `rich` for terminal tables. Contributors: Arush Kumar, Ayushi Shukla. Rebuilt into a full product per the Repository Completion Framework, Phase 1 report dated this same pass (`docs/PHASE1-COMPLETION-REPORT.md`).

## Product decisions (confirmed by Arush)
- **Web stack**: FastAPI backend + web frontend — a real hosted product, not CLI-only.
- **AI Suggestions**: wire up real AI (Anthropic Claude), not a roadmap placeholder — gated to Pro/Enterprise.
- **Billing**: wire real Stripe checkout + webhooks this pass, not "Coming soon."

## Pricing (as given in the original roadmap)
Free / Pro $15/month / Enterprise $49/month.

## Explicitly out of scope for this pass
- Username Checker merge — that repo's code was never provided to this session; cannot merge logic that hasn't been shared.
- Deep commit-level analysis and contribution heatmaps — would require GitHub GraphQL API + broader auth scopes; not justified for v1.
- Multi-seat team accounts — single-user accounts only.

## Tech choices and why
- **Anthropic Claude** for AI Suggestions (not OpenAI) — matches the Arush Labs ecosystem's existing "Adeel AI" positioning and this being an Anthropic-assisted build.
- **SQLite for dev / Postgres for prod** via a single `DATABASE_URL` — avoids local setup friction while staying production-ready.
- **Static frontend served by FastAPI directly** (no Next.js/Node build step) — consistent with how `arush-labs` and `arush-portfolio` are built, and avoids needing `npm install` in environments without network access.
- **Dual auth (JWT + API key)** — JWT for the web session, API key for CLI/programmatic use, so the same account works across all three surfaces (web, API, CLI).

## Known limitation carried forward from Phase 1
Anonymous/unauthenticated free-tier requests are rate-limited globally rather than per-IP (see ARCHITECTURE.md). Flagged, not silently ignored — fix requires IP resolution logic that depends on the actual deployment's proxy setup, so it's deferred to Phase 5/deployment rather than guessed at now.

## Links
- Original repo: https://github.com/arushkumar-aiml/GitHub-Intel-AI
- GitHub Pages (currently stale — repo had no static site content prior to this rebuild): https://arushkumar-aiml.github.io/GitHub-Intel-AI/
