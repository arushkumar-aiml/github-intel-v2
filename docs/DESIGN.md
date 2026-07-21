# DESIGN — GitHub Intel

## Direction
Same visual language as the rest of the Arush Labs product line (`arush-labs`, `arush-portfolio`) — dark, blue + cyan, glassmorphism, Apple/Linear/Vercel restraint. This product's frontend literally reuses that shared stylesheet as its base, extended with product-page-specific components.

## What's new for this page
- **Live demo box** (`#demo`) — a real input + button that calls `/api/analyze/{username}` and renders actual scores, not mocked data. This is the product's proof-of-value moment, so it sits right under the hero, before any pricing.
- **Score cards** (`.score-card`) — three-up display of Repository Score, README Score, and Followers, using the same gradient-text number treatment as the company site's `.stat` component for visual consistency.
- **Pricing grid** (`.pricing-grid` / `.price-card`) — three-tier card layout, Pro marked `.featured` with a "Most popular" ribbon and glow border, matching standard SaaS pricing page conventions without breaking the site's restrained aesthetic (no bright colors outside the established blue/cyan palette).

## Color/type
Identical tokens to the Arush Labs company site (`--bg`, `--blue`, `--cyan`, Space Grotesk / Inter / JetBrains Mono) — see that project's `docs/DESIGN.md` for the full token table. Not re-documented here to avoid drift between the two.

## States
- **Loading**: `.demo-loading` shows a plain mono-font "Fetching profile data…" — no skeleton animation for v1, kept simple.
- **Error**: `.demo-error` shows the exact backend error message (rate limit, user not found, etc.) — real errors, not generic "something went wrong" text, since the backend already returns clean, specific messages.
- **AI-gated**: when `ai_suggestions` is null in the API response (free tier), the results panel shows an inline upgrade prompt instead of hiding the section entirely — makes the Pro feature visible without paywalling the whole result.

## Explicit non-goal for this pass
No dedicated login/signup UI yet — `startCheckout()` currently expects a JWT already in `localStorage` and shows a plain alert if missing. A real auth UI (signup/login forms, API key display, account page) is scoped for the next pass — see PHASE.md.
