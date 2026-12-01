# Product Snapshot: Touchdown (`touchdown`)

- **Stage:** launched
- **URL:** https://gettouchdown.online
- **Tagline:** Per-trip travel eSIM with a 30-minute landing connectivity guarantee — no app, giftable, from $1.99.
- **Detected Stack:** Node.js / TypeScript/JS
- **Source Git SHA:** `8a9711d28f86d14d1425cbddaedccbe40a9c339c`
- **Synced At:** 2026-12-01T09:54:49Z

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
- `ARCHITECTURE.md`
- `DESIGN.md`
- `PRODUCT.md`
- `README.md`
- `RICE.md`
- `SITE_ARCHITECTURE.md`
- `apps/web/public/llms.txt`
- `apps/web/public/robots.txt`
- `audit/00-baseline.md`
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
- `docs/BOARDING_PASS_PANEL.md`
- `docs/CATALOGUE_SYNC.md`
- `docs/COPY_VOICE.md`
- `docs/DAILY_PLANS.md`
- `docs/DOODLE_CAST.md`
- `docs/ESIMGO_INTEGRATION.md`
- `docs/ESIMPAL_TEARDOWN.md`
- `docs/LAYOUT_MEASURE.md`
- `docs/LEGACY_DODO.md`
- `docs/OBSERVABILITY.md`
- `docs/PACK_LADDER.md`
- `docs/PRICING_EVIDENCE.md`
- `docs/REGIONAL_COVERAGE.md`
- `docs/SALES_MARKETING_PLAYBOOK.md`
- `docs/SMS_DELIVERABILITY.md`
- `docs/SUPABASE.md`
- `docs/reports/load-test-2026-11-01.md`
- `docs/reports/margin-after-gateway-2026-11-12.xlsx`
- `docs/reports/margin-after-gateway-2026-11-16.xlsx`
- `docs/reports/playwright-review-2026-09-03.json`
- `docs/reports/sbom-2026-11-02.json`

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

## Doc: `docs/PRICING_EVIDENCE.md`
# Pricing: dated evidence behind the rules

**The rules themselves live in `AGENTS.md`** under "Money rules". This file holds the
measurements, dates and incident narrative that justify them. Read this when you need to
know *why* a rule exists, or before changing one.

## Retail math

`max(ceil50(wholesale × 2.0), $1.99)` per SIM. Family is 4x the landing price.

2.0x wholesale is a 40% net margin after a 10% gateway fee. The `$1.99` floor is the
lowest price at which a **$0.30 fixed card fee** is not 30% of revenue.

The old 2.5x/3.0x ramp priced us 2-4x above the market floor, and its `$3.90` floor bound
most corridors. Retired.

## The price floor re-check (2026-11-16)

The owner asked again for "we are one of the cheapest, if not the cheapest". Per the rule in
AGENTS.md, the live single-country floor was re-fetched before answering, not argued from
the curated compare table.

**First pass was a mistake, kept here because the correction is the point.** That pass judged
the whole product by **1GB / 7 days**, found a seller at USD 1.00 against our $1.99 floor, and
built copy around it. The owner pushed back correctly: 1GB is the worst possible lens. It is
the rung we floor at $1.99 and leave uncapped, and the rung a single-country seller can price
at cost to buy a customer. The rungs that decide a per-GB verdict are 3GB and up.

### What a comprehensive comparison actually shows

96 like-for-like pairs (same data size, and a competitor plan valid at least as long as ours)
across the 20 destinations in `competitor-prices.json` (book date 2026-10-20), recomputed
against the 2026-11-16 dataset by `tools/check-ladder-claims.mjs`:

| Tier | Cheaper in | Median vs the book reference |
|---|---|---|
| 1GB / 7d | 17 of 20 | 33% below |
| 3GB / 30d | 18 of 20 | 43% below |
| 5GB / 30d | 18 of 20 | 37% below |
| 10GB / 30d | 18 of 18 | 29% below |
| 20GB / 30d | 17 of 18 | 8% below |
| **All** | **88 of 96** (tie 3, pricier 5) | **32% below** |

We are cheaper in at least one comparable pack in **all 20 destinations**. The five pairs we lose: AE 3GB ($10.00 vs $8.99),
AE 5GB ($16.00 vs $11.99), MX 3GB ($10.00 vs $9.99), MX 5GB ($15.00 vs $13.99), US 1GB
($2.00 vs $1.99). The gap closes as the pack grows, which is the honest shape of a 2x rule
against a market that clears near the wholesale floor at 20GB.

### The one place a cheaper store really exists, and why

`roamic.com` (Shopify storefront, brand Roamic, India/USD storefront) is **not** the
`roamiapp.com` bran

[Snapshot excerpt: first 2500 of 22720 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/reports/load-test-2026-11-01.md`
# Load and concurrency test, 2026-11-01

**What this answers:** how many concurrent checkouts and how many eSIMs this
system processes before it degrades, and what actually breaks first.

**Scope.** Production build (`next build --webpack`, `next start`), one local
Node process, mock payments + mock eSIM + console comms, SQLite file DB. No live
vendor was touched: no Lemon Squeezy, no eSIM Access, no real money, no real
provisioning. Every scratch DB was deleted and every server was stopped after
the run.

Latency numbers below are **local**, so they measure our code, not the network.
Production latency is dominated by Turso round trips and the payment gateway,
neither of which exists in this harness. The throughput ceilings and the
correctness findings are the parts that transfer.

---

## 1. Throughput ceilings, one process

Payment leg (`POST /api/checkout`, writes an order row, no fulfilment), on a
WAL-mode DB, 4,000 requests per level:

| concurrent | rps | p50 | p90 | p99 | errors |
|---|---|---|---|---|---|
| 1 | 2,205 | 0 ms | 1 ms | 2 ms | 0 |
| 8 | 2,920 | 2 ms | 5 ms | 7 ms | 0 |
| 32 | 2,873 | 10 ms | 14 ms | 28 ms | 0 |
| 64 | 3,050 | 20 ms | 23 ms | 41 ms | 0 |
| 128 | 3,095 | 29 ms | 38 ms | 386 ms | 0 |
| 256 | 3,122 | 66 ms | 79 ms | 664 ms | 0 |

Sustained soak, 60 seconds at 64 concurrent on a table that grew to 370k orders:
**181,299 checkouts, 3,019 rps, zero errors, p50 19 ms, p99 40 ms.** Table size
from 162k to 370k rows did not move throughput, so the indexed inserts stay flat
at this scale.

Provisioning leg (`POST /api/webhooks/mock` → `fulfillPaid`, mock eSIM, one
profile per order):

| concurrent | rps | p50 | p90 | p99 | errors |
|---|---|---|---|---|---|
| 8 | 545 | 11 ms | 23 ms | 39 ms | 0 |
| 32 | 625 | 47 ms | 56 ms | 104 ms | 0 |
| 128 | 618 | 201 ms | 217 ms | 300 ms | 0 |
| 512 | 628 | 639 ms | 862 ms | 1,539 ms | 0 |

Realistic mix, payment and provisioning lanes together for 25 s at 32 + 32
concurrent: **756 payments/s and 222 eSIM/s, 978 combined ops/s, zero errors.**

**Headline for one process: ~3,000 concurrent checkouts per second, ~620 eSIMs
provisioned per second.** Both are flat from 32 to 512 concurrent, which is the
signature of a saturated CPU, not a blocking bottleneck.

## 2. Where the wall actually is

**The 512+ connection resets are the OS, not us.** Past ~500 concurrent sockets
the client sees `ECONNRESET`. `/api/health` (no DB, no logic) fails identically
at the same concurrency, so it is the local 

[Snapshot excerpt: first 2500 of 11086 chars. The rest is only readable when the local repo is available.]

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

[Snapshot excerpt: first 2500 of 4752 chars. The rest is only readable when the local repo is available.]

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

[Snapshot excerpt: first 2500 of 16414 chars. The rest is only readable when the local repo is available.]
