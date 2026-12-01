# Product Snapshot: owntime (`owntime`)

- **Stage:** launched
- **URL:** https://owntime.click
- **Tagline:** Time tracking, expenses, and client invoicing for freelancers and small studios on macOS — buy once ($99 early-bird / $149), own forever.
- **Detected Stack:** unknown
- **Source Git SHA:** `ccffb0363a199280e461caff42c72e774383e285`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Up to 3 people per license, local file on Mac, no subscription. Honest catch: no team dashboards, forecasting, auto-sending, or payment processing.

## Documentation Files
- `APP_REVIEW.md`
- `COMPETITIVE_BRIEF.md`
- `CONTENT_50_IDEAS.md`
- `COPY_AND_ROADMAP_PLAN.md`
- `DEVELOPMENT_PLAN.md`
- `FEATURE_ROADMAP.md`
- `LAUNCH_READINESS.md`
- `OUTREACH.md`
- `PERSONAS.md`
- `PRODUCT_SCREENS.md`
- `SITE_ARCHITECTURE.md`
- `TOGGL_GAP_ANALYSIS.md`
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
- `audit/15-remediation-log.md`
- `audit/_notes/app-ux.md`
- `audit/_notes/devops.md`
- `audit/_notes/web-dist.md`
- `audit/_raw/app-build.txt`
- `audit/_raw/app-tsc.txt`
- `audit/_raw/app-vitest.txt`
- `audit/_raw/bench-save.txt`
- `audit/_raw/capture-probe-after.txt`
- `audit/_raw/capture-probe.txt`
- `audit/_raw/cargo-clippy.txt`
- `audit/_raw/cargo-test.txt`
- `audit/_raw/contrast-live-after.txt`
- `audit/_raw/gitleaks-history.txt`
- `audit/_raw/invoice-rounding.txt`
- `audit/_raw/landing-build.txt`
- `audit/_raw/live-headers-home.txt`
- `audit/_raw/perf-entries-view-after.txt`
- `audit/_raw/perf-entries-view.txt`
- `audit/_raw/perf-other-views.txt`
- `audit/_raw/semgrep.txt`
- `audit/_raw/trivy.txt`
- `audit/_raw/ux/contrast-personas.txt`
- `audit/_raw/ux/contrast.txt`

## Recent Commits
- `ccffb03 fix(buy): drop the embed checkout and the dead lemon.js hook`
- `0a1330b copy(site): merge the blog CTA and download headline fragments`
- `abe0ac9 copy(site): two bare negation lists and one heading`
- `2004c81 copy(site): merge the last staccato negation fragments`
- `a04ef4b copy(site): flatten the remaining "No X, no Y." fragment runs`
- `7d406a9 copy(site): remove the "X, not Y" antithesis from pages and posts`
- `ab3851e docs(AGENTS): 0.4.12 hashes and the verified CI-gated deploy`
- `dcc3937 docs(site): point downloads and upgrade advice at 0.4.12`
- `becfc0a release: 0.4.12 artifacts and updater feed`
- `e85512a docs(release): 0.4.12 changelog, feed notes and version stamps`

## Doc: `APP_REVIEW.md`
# owntime — Product & Design Review
**Date:** 2026-08-23 · **Build reviewed:** Tauri 0.1.0 with SQLite storage, Phase 1 + 2 features
**Skills applied:** `product-strategy-session` (deanpeters, 2.5K), `ux-audit` (jezweb, 2.3K), `heuristic`/Nielsen-10+6 (educlopez ui-craft, 506), `frontend-design` (anthropics), `macos-design-guidelines`, `micro-saas-launcher`

---

## Part 1 · UX Audit (interaction-first walkthrough)

**Method:** Scripted real-browser session (Chromium via puppeteer) against the built bundle over HTTP — every view visited, interactive elements counted, full invoice lifecycle exercised, keyboard shortcuts fired, fresh-context empty state checked.

### Interaction Manifest (all 11 views render ✓)
| View | Buttons | Inputs | Verdict |
|---|---|---|---|
| Today | 15 | 3 | renders ✓ |
| Timesheet | 13 | 0* | renders ✓ (*cells clickable, no inputs when week has rows) |
| Entries | 19 | 11 | renders ✓ |
| Clients & Projects | 16 | 2 | renders ✓ |
| Estimates / Expenses / Reports / Invoices / New Invoice / Import / Settings | 12–14 | 0–11 | all render ✓ |

### Flow verification
- Entry selection → Builder: **math correct** ($590 = 5h × $100 × 1.18 GST) ✓
- ⌘1 keyboard navigation works ✓
- Expense auto-inclusion into builder: **pipeline verified working** (initial "missing" reading was audit-seed error — minimal repro confirmed `1 unbilled · ₹250` survives boot into state)

### Findings & fixes applied during audit
| # | Sev | Finding | Status |
|---|---|---|---|
| F1 | Medium | `/favicon.ico` 404 — only console-error in the gate | ✅ Fixed inline SVG favicon |
| F2 | Low | Fresh-context empty state couldn't be verified via second tab (shared localStorage) | Test-harness artifact; manual check recommended |
| F3 | Medium | **Manual time entry lives only on Entries view** — Today shows the ⌘N hint but the form is elsewhere | Open: add compact quick-log to Today |
| F4 | Low | Timesheet cells with existing entries offer no inline *edit/delete* (must go to Entries) | Accepted for v0.x; revisit if users complain |

**Verdict: Conditional Pass** — zero JS errors across all views post-fix, all flows functional; Medium/Low items above remain.

---

## Part 2 · Heuristic Scorecard (Nielsen 10 + 6 laws)

| Heuristic | Score | Finding |
|---|---|---|
| 1. Visibility of system status | **5** | Punch strip always visible; toasts on every action; live timer ticks seconds |
| 2. Match system ↔ real world | **4** | "Mark sent/paid", invoice numbers, timesheet langua

[Snapshot excerpt: first 2500 of 7537 chars. The rest is only readable when the local repo is available.]

## Doc: `COMPETITIVE_BRIEF.md`
# Competitive brief — owntime
**Date:** 2026-09-12 · **Method:** live pricing pages, same day · **Not:** a TAM study

This is the snapshot that was missing before launch. Comparison pages (`/vs/*`) are positioning. This file is current list prices and the one competitor that can actually steal the buy-once story.

Sources accessed 2026-09-12:
- https://www.getharvest.com/pricing
- https://toggl.com/pricing/
- https://clockify.me/pricing (plan names from site nav: Free / Basic / Standard / Pro / Enterprise)
- https://timingapp.com/pricing (JSON-LD AggregateOffer lowPrice 10 / highPrice 168; copy refers to monthly and annual **subscriptions**)

Prices move. Re-check before any post that quotes a competitor number.

---

## Market (tight)

Solo consultants and 2–6 person studios who bill time, sit at a desk, and just watched a tracker reprice them — or who are tired of renting the file. Not: 15-person shops, phone-first trackers, Forecast users, in-product card payments.

Key success factor in this slice is not features. It is **exit cost**. Harvest/Toggl/Clockify win on polish and mobile. Timing wins on Mac auto-track. owntime wins only if "the file is yours and the price cannot move" is the job.

---

## Direct set (5)

### 1. Harvest (Bending Spoons) — the trigger, not the current list price

- **Public list (2026-09-12):** Free $0 forever (1 seat, 2 projects, tracking + invoicing). Teams from **$9/seat/mo** annual ($108/yr) or **$11/seat/mo** monthly. Advanced from **$14/seat/mo** annual ($168/yr) or ~**$17/seat/mo** monthly.
- **Do not quote $9 as "the hike."** The 2026 acquisition repriced *existing* customers; public list today looks like a normal SaaS ladder. The rug-pull story is still true as a *mechanism*. It is not true as "Harvest costs $2,000/mo now."
- **Wins:** mobile, Forecast, in-product payments, 20 years of edge cases, integrations.
- **Loses:** data on their servers; price can move again; needs a connection.
- **Threat:** a freelancer on Harvest Free ($0, 2 projects) has no reason to pay $99 until they outgrow 2 projects or get scared. Your wedge is billed time + invoice PDF + ownership, not beating Free.

### 2. Toggl Track

- **Public list (2026-09-12):** Free **$0**. Paid rungs **$9** and **$16** (and a second cluster **$12 / $24** on the same page — likely annual vs monthly or a second product). Treat as ~$9–18/user/mo until you click through a checkout.
- **Wins:** free tier is real; phone and watch; polish; teams.
- **Loses:** invoi

[Snapshot excerpt: first 2500 of 6599 chars. The rest is only readable when the local repo is available.]

## Doc: `CONTENT_50_IDEAS.md`
# owntime — Top 50 Content Ideas
**Date:** 2026-09-02 · **Source:** content-gap-analysis against owntime.click, Harvest, Toggl Track, Clockify + the anti-rug-pull wedge
**Voice rule (every title):** plain, specific, one number beats three adjectives, no em dashes, concede real competitor wins.

Existing site is decision-stage only (`/vs/*`, `/pricing`, `/migration`, `/faq`). These 50 ideas extend that into an always-on content engine that feeds both search and AI citations, without chasing generic "what is time tracking" noise. Labels: **P0** quick win (this week), **P1** strategic build (this quarter), **P2** long term (moat).

---

## Cluster A · Ownership & the anti-rug-pull wedge (the story only we can tell)

| # | Working title | Target query / topic | Stage | Format | Why it wins |
|---|---|---|---|---|---|
| 1 | Your time tracker can't raise your price 15x if you own it | buy once software / saas rug pull | Awareness | Story post | The headline thesis, expanded from the hero into a full narrative with the 3 receipts |
| 2 | The anatomy of a rug pull: what actually happened to Harvest | harvest price increase bending spoons | Awareness | Timeline explainer | Newsjacks the trigger event; high AI-citation potential for "what happened to Harvest" |
| 3 | Worst case of buying beats best case of renting | buy vs rent software | Consideration | Math essay | The objection line from the launch pack, argued with real numbers |
| 4 | Octopus Deploy went $50 to $15,000. Nobody is exempt | octopus deploy price increase | Awareness | Case anecdote | Proves the pattern is industry-wide, not just Harvest |
| 5 | The anti-roadmap: features we refuse to build, and why | anti-roadmap / no team features time tracker | Consideration | Manifesto | Refusals are the positioning (per TOGGL_GAP_ANALYSIS: 15 deliberate ⛔) |
| 6 | Price certainty is architecture, not a promise | no server software / can't reprice | Consideration | Explainer | The structural argument: no server = nothing to reprice |
| 7 | Free forever is the most expensive plan | clockify free vs paid risks | Consideration | Warning essay | Turns the "Clockify is free" objection into a rug-pull story |
| 8 | Audit your stack for rug-pull risk in 20 minutes | saas acquirer risk checklist | Awareness | Checklist tool | Template-like, linkable, used by the fleeing-Harvest crowd |

## Cluster B · The Harvest exodus (highest intent, the +1500% crowd)

| # | Working title | Target query / topic | Stage | Format | Wh

[Snapshot excerpt: first 2500 of 11039 chars. The rest is only readable when the local repo is available.]

## Doc: `COPY_AND_ROADMAP_PLAN.md`
# Plan — Website copy first, then app #16, #22, #21, #19
**Date:** 2026-08-25 · **Owner:** Amit · **Status:** Draft for approval before build
**Skills:** `product-manager` (Square PRD + RICE + INVEST), `b2b-growth-strategist` (decision friction), `anti-ai-writing-style`

---

## Non-Goals — what we are NOT doing in this cut

- **Not rebuilding the app’s core loops** (timer, entries, invoices, import) — they’re shippable, 77/100 in audit, don’t touch
- **Not building team/multiplayer, Forecast, 100 integrations, or online payments** — anti-roadmap stays, they’d break the buy-once promise
- **Not chasing traffic content** (SEO lists, thought leadership) — decision-stage only, per `b2b-growth-strategist`
- **Not re-theming** — Punch-Card Modernism token set (`paper/ink/signal/paid`) and Space Grotesk / IBM Plex Mono stay
- **Not adding net-new pages** — we’re rewriting the 5 that exist (`/`, `/migration`, `/industries`, `/legal`, `/privacy`), plus the 8 industry slugs’ *copy* only

Why this matters: keeps the website work to ~3 days, not 3 weeks, so app work (#16 etc.) isn’t blocked.

---

## Square PRD — Website copy refactor

### PROBLEM
Small agencies who got the Harvest email (HN 49374920, r/freelance) land on our site and ask:
- “Is this actually for me or for a generic ‘freelancer’?” (ICP blur — we say “small agencies & consultancies” but never name who it’s *not* for)
- “Can I trust the import / PDF math?” (validation friction — dry-run proof lives in the *app*, not on marketing)
- “How is this different from Clockify free or just staying?” (comparison friction — we avoid naming alternatives)
- “What if you ghost me?” (founder risk — we bury the offline-forever answer in FAQ #1)

Evidence from your files:
- `OUTREACH.md` objection table: `Clockify is free / What if you abandon it? / No cloud sync? / Team features?` — the site doesn’t answer the first two above the fold
- `APP_REVIEW.md` scored **Visibility 5, Help 2, Onboarding FAIL** — help/discoverability drags 77/100
- `TOGGL_GAP_ANALYSIS.md`: you’ve marked *Teams, SSO, approvals* as ⛔ — but the site never says so, so wrong-fit leads enter the funnel

Current workaround for buyers: email you. That’s our concierge, not a funnel.

### SOLUTION
Rewrite the 5 pages + 8 industry slugs in place, decision-stage first, using buyer’s exact language (“we got the email”, “my history hostage”, “$130 to far more overnight”). Every claim gets a constraint. Every feature gets proof you can verify without scrolling

[Snapshot excerpt: first 2500 of 9751 chars. The rest is only readable when the local repo is available.]
