# Product Snapshot: Touchdown (`touchdown`)

- **Stage:** launched
- **URL:** https://gettouchdown.online
- **Tagline:** Per-trip travel eSIM with a 30-minute landing connectivity guarantee — no app, giftable, from $1.99.
- **Detected Stack:** Node.js / TypeScript/JS

## Notes
Sells certainty at wheels-down; refund if offline within 30 minutes of landing (when configured pre-flight).

## Manifest Metadata
```json
{
  "package_json": {
    "name": "touchdown",
    "version": null,
    "description": null,
    "scripts": [
      "dev",
      "build",
      "landing"
    ],
    "dependencies": []
  }
}
```

## Documentation Files
- `AGENTS.md`
- `ARCHITECTURE.md`
- `DEPLOY.md`
- `DESIGN.md`
- `PRODUCT.md`
- `README.md`
- `RICE.md`
- `SECURITY.md`
- `SITE_ARCHITECTURE.md`
- `.agents/skills/community-forum/SKILL.md`
- `.agents/skills/community-launch-runner/SKILL.md`
- `.agents/skills/community-launch-runner/references/channel-matrix.md`
- `.agents/skills/hacker-news-strategy/README.md`
- `.agents/skills/hacker-news-strategy/SKILL.md`
- `.agents/skills/indie-hacker-strategy/SKILL.md`
- `.impeccable/critique/2026-09-21T14-45-31Z__index-html.md`
- `.impeccable/critique/2026-09-21T15-04-04Z__index-html.md`
- `.impeccable/critique/2026-09-21T15-15-06Z__index-html.md`
- `.impeccable/critique/2026-09-21T16-40-29Z__index-html.md`
- `.vercel/README.txt`
- `.workbuddy-ai/memory/2026-09-07.md`
- `apps/web/AGENTS.md`
- `apps/web/CLAUDE.md`
- `apps/web/.vercel/README.txt`
- `apps/web/public/llms.txt`
- `apps/web/public/robots.txt`
- `apps/web/public/.well-known/security.txt`
- `audit/00-baseline.md`
- `audit/01-security.md`
- `audit/02-data-privacy.md`
- `audit/03-reliability.md`
- `audit/04-performance.md`
- `audit/05-scalability.md`
- `audit/06-maintainability.md`
- `audit/07-testing.md`
- `audit/08-cicd-supply-chain.md`
- `audit/09-finops.md`
- `audit/10-ux-a11y.md`
- `audit/11-adoption.md`
- `audit/12-distribution.md`
- `audit/13-revenue.md`
- `audit/14-roadmap.md`

## Recent Commits
- `8a9711d copy: remove the "X, not Y" AI-writing frame`
- `d3fbb29 ci/test: verify all COLUMN_MIGRATIONS on stripped legacy DB and probe /api/stats on deploy`
- `6ab3fc6 fix(db): run ALTER TABLE migrations before CREATE INDEX on pre-existing tables`
- `7df44e1 Wave 2: scale/SQL/cache, auth/lease/CI hardening, split token TTL, A11Y, SEO redirects, multi-GB group/embed, consent & DSAR`
- `9b95c5b fix: wave 1 security, billing, perf, UX, and CI hardening`
- `0ac2e91 fix(se-asia): shorten the 98-character mono line CI's rendered layout gate rejected`
- `8c45c1a chore(attribution): type the report rows (any ratchet)`
- `5a6bddd feat(lifecycle): one-click unsubscribe for nudge mail, honoured by the cron`
- `414a556 feat(corridors): a destination page opens with its own city already priced`
- `1619d61 fix(embed): payment handoff is a real link, and nothing says Covered before payment`

## README Excerpt
# Touchdown — Land online. Or the landing's on us.

**No app. From $1.99. Flight-aware. Gifted for parents. Credit never expires.**

We are not an eSIM store. We sell certainty at wheels-down.

`AGENTS.md` is the rules index and the source of truth. Where this file,
`ARCHITECTURE.md` or `DEPLOY.md` disagree with the code, the code and `AGENTS.md`
win.

**Sales and marketing:** start with the [unified playbook](<docs/SALES_MARKETING_PLAYBOOK.md>) for priorities, outreach, partner onboarding, lifecycle, launch, and paid-test gates.

## Run in 60 seconds (no provider keys)

```bash
cp .env.example apps/web/.env.local   # PAYMENTS_PROVIDER=mock works today
cd apps/web && npm install && npm run dev
# → http://localhost:3000
```

`TURSO_DATABASE_URL=file:./touchdown-local.db` is the local database (gitignored);
the schema initialises itself on the first query. Checkout still needs it on mock:
the order row is persisted before the provider is called.

Try checkout without any provider keys:
```bash
curl -X POST http://localhost:3000/api/checkout \
  -H "Content-Type: application/json" \
  -d '{"flight":"TP1842","from":"LIS","to":"MAD","email":"you@example.com","product":"landing"}'
# → { checkoutUrl: "/checkout/success?orderId=td_xxx..." }
```

## Check before you push

```bash
git config core.hooksPath .githooks   # once per clone
npm --workspace touchdown-web run test:unit
npm --workspace touchdown-web run typecheck
tools/preflight.sh                   # gates, mirrors, placeholders, staged hygiene
tools/preflight.sh --full            # adds tests + typecheck (what pre-push runs)
```

## What's in here

```
touchdown/
  index.html, eu/, us-mx/, se-asia/   ← static pages, mirrored into apps/web/public/
  apps/web/                           ← the Next app and the only deploy root
    app/api/                          ← checkout, webhooks, wallet, cron, admin
    lib/payments/                     ← PRICES, getProvider(), dynamic pricing
    lib/esim/                         ← wholesale dataset, coverage, provisioning
    lib/schema.ts                     ← the DDL the database initialises from
  tools/                              ← generators and the gates that check them
  brand/, ads/                        ← marks and ad/og-image HTML sources
  docs/                               ← the evidence behind the rules in AGENTS.md
```

Every root page has a byte-identical mirror in `apps/web/public/`; `preflight`
diffs them. Generated pages come from `tools/gen-corridors.mjs`, never by hand.

## Payments

**Lemon Squeezy is the live Merchant of Record.** The registry is
`mock | lemonsqueezy`; an unknown id fails closed. Amounts are cents everywhere.

Dodo is retired for new money (they asked us to stop accepting payments for this
site on 2026-10-02); refunds on already-paid Dodo orders only, see
`docs/LEGACY_DODO.md`. Stripe is not an option for an Indian entity. Cashfree was
the fallback candidate and is not wired.

Prices are destination-dynamic, derived from the committed wholesale dataset.
The 1GB entry tier is uncapped so it always covers its own cost; larger packs are
capped and a tier over its cap is omitted, never clamped into saleability.

## Deploy

Production is the Vercel project **`web`**, canonical site
**https://gettouchdown.online**.

```bash
cd apps/web && vercel --prod --yes
```

- Never run `vercel` from the repo root: it creates a second project with no env.
- The build must be `next build --webpack`. Turbopack externalises `@libsql/client`
  and every database route 500s.
- Env is pinned at build time: a dashboard or CLI edit does nothing until a redeploy.
- The database is Turso (libSQL), not Supabase. Preview deployments currently share
  the production database, so treat preview as production for data.

## Thesis

Tell us who's flying, when, and whose phone is not allowed to break. We'll handle
the rest.

## Doc: `AGENTS.md`
- Google tag `G-38T15VXKF8` is in every page's HTML, the Next root layout (`app/analytics.tsx`, skipping `/checkout/success`, `/status`, `/tracker`, `/embed`, stripping query strings from `page_location`, and running GA4 Consent Mode v2 default-denied until `td_analytics_consent=granted`), and the corridor generator template (regen-safe). `/privacy` discloses it: keep that true if analytics changes.
- **The tag collected nothing from the day it was added until 2026-09-21:** `script-src` in `next.config.mjs` allowed only `'self' 'unsafe-inline'`, so the browser blocked `googletagmanager` while the *inline* stub still defined `window.gtag`. Console looked healthy, GA4 stayed empty, and `/privacy` described a tool we were not running. Fix needed `googletagmanager` in `script-src` **and** the GA4 coloading hosts in `connect-src`: `sendBeacon` is governed by `connect-src`, so allowing the script alone still reports nothing. `tools/check-csp-origins.mjs` (wired into `preflight`) now derives the origins the HTML loads and fails if the CSP would not allow them, so this cannot silently return.
- **"It renders" is not "it works."** `check-inline-js` passed over a `const` reassignment that threw the moment anyone ticked *I already landed*, and a CSP block hid an entire analytics integration. Only a real browser run catches either: drive the page with Playwright against a local dev server and assert behaviour, then delete the probe (never commit it). Local Next needs `bypassCSP: true` or dev hydration never starts (dev bundles use `eval`, which our CSP correctly forbids) and every client state silently fails; production is unaffected.

**Docs:** README/ARCHITECTURE/DEPLOY and docs/OBSERVABILITY.md match the code as of 2026-11-18; code + this file win. `docs/SUPABASE.md` and `docs/ESIMGO_INTEGRATION.md` are legacy.

**This file is a rules index, and it has a hard 64KB instruction budget.** Rules live here; the measurements, dates and incident narrative behind them live in `docs/` so they cannot crowd the rules out. When a rule needs more than a line, put the evidence in one of these and leave a pointer:

- `docs/PRICING_EVIDENCE.md`: retail math, the below-cost locales, pack caps, market-raise qualification, the five mirrors
- `docs/REGIONAL_COVERAGE.md`: the 9 regions, region budget, promo windows, safety net, the coverage picker
- `docs/PACK_LADDER.md`, `docs/DAILY_PLANS.md`, `docs/LEGACY_DODO.md`, `docs/DOODLE_CAST.md`, `docs/BOARDING_PASS_PANEL.md`, `docs/LAYOUT_ME

[Truncated at 2500 characters]

## Doc: `ARCHITECTURE.md`
# Touchdown — Architecture

**Status:** live at https://gettouchdown.online. One repo, one deploy, one
database. `AGENTS.md` is the rules index; this file is the shape of the system.

## Why this shape

- The landing IS the product. There is no separate marketing site and no app
  shell: the same paper/ink/yellow runs from the first page to the install email.
- Touchdown is a promise, not a dashboard. Everything exists to make one
  guarantee checkable: land online, or the landing is on us.
- India constraint: no Stripe, so payments sit behind a provider abstraction and
  a Merchant of Record carries the tax.

## Structure

```
touchdown/
  index.html, eu/, us-mx/, se-asia/   ← static sources of truth
  apps/web/                           ← the Next app, and the only deploy root
    app/
      api/checkout/                   ← prices, refuses, persists, opens checkout
      api/webhooks/[provider]/        ← HMAC-verified payment events
      api/wallet/                     ← credit purchase, spend, daily extension
      api/cron/                       ← flight-check, catalogue-sync dispatch
      api/admin/unfulfilled/          ← retry queue + prepaid float
      checkout/success/               ← install link, top-up panel, refund form
      wallet/, status/, privacy/, terms/, embed/, affiliates/, tracker/
    lib/
      payments/                       ← mock | lemonsqueezy, dynamic pricing
      esim/                           ← dataset, coverage, provisioning, balance
      flights/                        ← route + status providers, airport data
      comms/                          ← email driver, templates
      db.ts, schema.ts                ← libSQL client and the DDL it initialises
      fulfill.ts, refunds.ts, wallet.ts, install-token.ts
    public/                           ← byte-identical mirrors of the static pages
  tools/                              ← generators and the gates that check them
```

`app/page.tsx` does not exist: `next.config.mjs` rewrites `/` to `landing.html`,
so the landing is the static file, not a React wrapper. Every root page has a
mirror in `apps/web/public/`, and `preflight` diffs them.

## Money path

1. `POST /api/checkout` resolves the arrival city to an ISO (the destination is a
   price input), refuses pre-payment on an unresolvable city or an unserved ISO,
   prices from the committed wholesale dataset, then writes the order row and
   opens the provider session **concurrently**. A row failure is a 503 and never

[Truncated at 2500 characters]

## Doc: `DEPLOY.md`
# Deploy — Touchdown

Production is the Vercel project **`web`**, canonical site
**https://gettouchdown.online** (also `www`). The CLI from `apps/web` is the
source of truth, not GitHub auto-deploy.

## 1. Ship

```bash
cd ~/Projects/touchdown/apps/web
vercel --prod --yes
```

- **Never run `vercel` from the repo root.** The root `vercel.json` + `.vercel/`
  creates a second project with none of the env.
- The build must be `next build --webpack` (already the `build` script). Turbopack
  externalises `@libsql/client` and every database route 500s on Vercel.
- **Env changes need a redeploy.** Deployed runtimes pin env at build, so a
  dashboard or CLI edit does nothing until the next `vercel --prod`. This caused a
  real outage: `CRON_SECRET` re-saved without a redeploy left flight-check 401ing
  silently.
- CLI-saved vars are `Secret` type: hidden from the dashboard AND `vercel env
  pull`, and unreadable. If you need a value back, save it with `--type config`.
- **Preview deployments share the PRODUCTION Turso database.** Preview defaults to
  `PAYMENTS_PROVIDER=mock` with `MOCK_PAYMENTS=1`, so nothing can be charged, but a
  preview writes real rows. Probe with read-only routes and treat preview as
  production for data. Preview also lacks `LEMONSQUEEZY_*` and `ESIMACCESS_*`, so
  it cannot validate a change to payments or provisioning at all.

Verify after every deploy — a green deploy is not a verified site:

```bash
curl https://gettouchdown.online/api/health
# → {"ok":true,"time":"…"}   (deliberately no provider: that is disclosure)
curl -H "Authorization: Bearer $ADMIN_SECRET" https://gettouchdown.online/status
# → the resolved driver per channel; a wrong-channel driver is flagged
curl "https://gettouchdown.online/api/checkout?to=MAD"
# → the destination quote the CTA will charge, plus dynamic.datasetDate
```

Then open the live page and check the content is current. `/api/health` and
`/status` are the deploy checklist: never "fix" them by removing them.

## 2. Turso — create the database (schema runs itself)

The SQLite schema auto-initializes on first query — **no SQL to paste**.

1. turso.tech → sign up (free tier) → install the CLI:
   `curl -sSfL https://get.tur.so/install.sh | bash`
2. `turso auth login` → `turso db create touchdown`
3. Get the two values:
   ```bash
   turso db show touchdown --url      # → TURSO_DATABASE_URL  (libsql://…)
   turso db tokens create touchdown   # → TURSO_AUTH_TOKEN
   ```
4. Add to Vercel Env 

[Truncated at 2500 characters]

## Doc: `DESIGN.md`
# DESIGN.md — Touchdown

## Visual Thesis
Airport arrivals board meets utility passport. Not telecom, not SaaS — it's travel ops. Swiss grid, mono for data, serif for promise, brutal trust signals. Feels like an airline, not an eSIM site.

## Palette — Committed, light, high-contrast
- Paper: #FAF8F5 (warm paper, not pure white)
- Ink: #0F1115 (near-black)
- Concrete: #E8E4DE (dividers, cards)
- Runway Yellow: #FFD60A (accent, guarantee seal, live dot)
- Signal Black: #0F1115 used at 60% for secondary
- Alert Red: #FF3B30 (only for home-roaming warning)
- Success Green: #0A7A3B (online status)

All color commits at field level: yellow owns the guarantee + CTA, not scattered chips.

## Typography
- Display: Instrument Serif (or Canela / Editorial, fallback: Georgia) — for "Land online." headlines. Character, not neutral.
- Body: Inter / Suisse Int'l — neutral, tight
- Mono: JetBrains Mono / IBM Plex Mono — flight codes, timers, network data, guarantees

## Materials
- Arrivals-board typography (mono FLIGHT field)
- Passport stamps / boarding pass perforations
- Dashed runway lines, subtle
- Stamp seals for guarantee
- No gradients, no glass, no generic illustrations. Real screenshots of Settings > Cellular only.

## Layout
- 12-col grid, hairline rules (1px #E8E4DE) instead of shadows
- Cards are bordered, not shadowed, 12px radius, perforated edge for tickets
- Density: hero is thesis + interactive widget (not a header), then proof immediately

## Signature Interaction
Flight-aware progress: FLIGHT -> INSTALL -> ARMED -> LANDED -> ONLINE. Ticks in real time with mono timers. Feels like FLT 1842 boarding.

## Cross-surface
Same system carries to dashboard/pass: boarding pass design language.

## Risk
Yellow + paper can feel budget airline if not craft-perfect. Commit fully: use yellow only for the integer that is the promise (10x, $3.9, live dot). Everything else stays paper/ink/concrete.

## Homepage screenshot section removed - 2026-10-15
- User feedback: the buttons inside the order-page and wallet screenshots looked interactive and confused buyers. Removed the entire "See it before you pay" section from the home page, with its two figures, captions, decor and unused screenshot-grid styles.
- The install-email figure and real checkout/wallet functionality are unchanged. The five remaining section doodles alternate left/right; the codemod and all three home mirrors stay in sync.

## Install-email figure removed - 2026-11-18
- User order: the purchase-emai

[Truncated at 2500 characters]
