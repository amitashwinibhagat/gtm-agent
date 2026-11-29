# Product Snapshot: owntime (`owntime`)

- **Stage:** launched
- **URL:** https://owntime.click
- **Tagline:** Time tracking, expenses, and client invoicing for freelancers and small studios on macOS — buy once ($99 early-bird / $149), own forever.
- **Detected Stack:** unknown

## Notes
Up to 3 people per license, local file on Mac, no subscription. Honest catch: no team dashboards, forecasting, auto-sending, or payment processing.

## Documentation Files
- `AGENTS.md`
- `APP_REVIEW.md`
- `COMPETITIVE_BRIEF.md`
- `CONTENT_50_IDEAS.md`
- `COPY_AND_ROADMAP_PLAN.md`
- `DEPLOY_RUNBOOK.md`
- `DEVELOPMENT_PLAN.md`
- `FEATURE_ROADMAP.md`
- `LAUNCH_READINESS.md`
- `OUTREACH.md`
- `PERSONAS.md`
- `PRODUCT_SCREENS.md`
- `SECURITY.md`
- `SECURITY_REVIEW.md`
- `SITE_ARCHITECTURE.md`
- `TOGGL_GAP_ANALYSIS.md`
- `.agents/skills/reddit-automation/SKILL.md`
- `.commandcode/taste/taste.md`
- `.commandcode/taste/taste/taste.md`
- `.netlify/functions-internal/___netlify-server-handler/README.md`
- `.netlify/functions-internal/___netlify-server-handler/public/llms-full.txt`
- `.netlify/functions-internal/___netlify-server-handler/public/llms.txt`
- `.netlify/functions-internal/___netlify-server-handler/public/pricing.md`
- `.netlify/functions-internal/___netlify-server-handler/public/robots.txt`
- `.netlify/functions-internal/___netlify-server-handler/public/downloads/README.md`
- `.netlify/static/llms-full.txt`
- `.netlify/static/llms.txt`
- `.netlify/static/pricing.md`
- `.netlify/static/robots.txt`
- `.netlify/static/downloads/README.md`

## Recent Commits
- `0a1330b copy(site): merge the blog CTA and download headline fragments`
- `abe0ac9 copy(site): two bare negation lists and one heading`
- `2004c81 copy(site): merge the last staccato negation fragments`
- `a04ef4b copy(site): flatten the remaining "No X, no Y." fragment runs`
- `7d406a9 copy(site): remove the "X, not Y" antithesis from pages and posts`
- `ab3851e docs(AGENTS): 0.4.12 hashes and the verified CI-gated deploy`
- `dcc3937 docs(site): point downloads and upgrade advice at 0.4.12`
- `becfc0a release: 0.4.12 artifacts and updater feed`
- `e85512a docs(release): 0.4.12 changelog, feed notes and version stamps`
- `7ddacd5 chore: bump to 0.4.12 in all five manifests`

## Doc: `AGENTS.md`
# AGENTS.md — owntime

Guidance for AI agents working in this repository. Read before making changes.

## Read this first — rules that are not optional

**Never report something as missing, broken, or blocked from a single negative
probe.** Prove the check can detect a *true positive* before you trust a negative.
This has already gone wrong: an agent ran
`security find-generic-password -s com.apple.gke.notary.tool -a writeamptyping-notary`,
read "could not be found", and told the user the release was blocked and their
notary credentials were gone. They were not. notarytool does not store its profile
where that legacy search looks, so the probe was a false negative, and a working
release was blocked on a check that could never have said "present".

**Use the authoritative tool, never a lookalike.** For notarization credentials,
the only valid test is:
`xcrun notarytool history --keychain-profile writeamptyping-notary` — exit 0 means
the profile works, and it lists real submission history.

Everything a release needs is present on the dev machine (verified 2026-09-14,
and again for the 0.4.11 release on 2026-10-20):
the Developer ID `Developer ID Application: DataDab LLP ([REDACTED_TEAM_ID])` (listed by
`security find-identity -v -p codesigning`), the updater key
`~/.tauri/owntime.key`, and the notary profile above. (R2/wrangler is no longer
needed: releases do not touch R2, see the deployment gotchas.) Do not tell the user
a credential is missing without running the
real command. If you cannot verify something, say you could not verify it — do not
convert "I could not see it" into "it does not exist".

**Never add a hard-failing gate on an unvalidated check.** `scripts/release.sh` has
a preflight; a probe that reports false negatives there blocks working releases.
Validate a new check positively before shipping it (make it fail on purpose once),
or make it a warning instead of an exit.

## What this repo is

owntime is a buy-once, local-first time tracking + invoicing desktop app for solo
consultants and small agencies. It competes with Harvest, Toggl Track, and Clockify
on ownership: one-time license, local SQLite file, no servers.

Key directories:

- `app/` — the Tauri (Rust + React/TS) desktop app. Data in one SQLite file at
  `~/Documents/owntime/timesheet.db` on the user's machine. Do not invent features
  here without checking the code — many roadmap items are deliberately NOT built
  (the anti-roadmap): no hosted team SaaS, no forecasting, no auto-sending
 

[Truncated at 2500 characters]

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

[Truncated at 2500 characters]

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

[Truncated at 2500 characters]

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

[Truncated at 2500 characters]
