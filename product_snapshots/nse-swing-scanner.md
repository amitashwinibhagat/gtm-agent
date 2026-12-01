# Product Snapshot: NSE Swing Scanner (`nse-swing-scanner`)

- **Stage:** experimental-free
- **URL:** https://nse-swing-scanner.netlify.app
- **Tagline:** Zero-cost serverless Nifty 500 swing-trade screener with 7 fail-closed gates and a public track-record report card.
- **Detected Stack:** unknown
- **Source Git SHA:** `4be6562b9a8eb0d082a0155317403538c4e11250`
- **Synced At:** 2026-12-01T09:54:50Z

## Notes
Free experimental product; publishes 5/10/20-day outcomes including losses. Not investment advice / not a registered research analyst.

## Compliance Rules
- SEBI: not a registered investment adviser or research analyst — never give buy/sell recommendations, tips, or target prices.
- Never promise or imply returns, win rates, or accuracy; include 'Not investment advice. Markets carry risk.' on any public copy.
- No backtest numbers unless they come verbatim from the repo with their caveats.

## Documentation Files
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- `FIXES.md`
- `PRODUCT.md`
- `PROJECT_REVIEW.md`
- `README.md`
- `backend/README.md`
- `backend/requirements-dev.txt`
- `backend/requirements.txt`

## Recent Commits
- `4be6562 1.8.3: signal accuracy, penalty recovery, regime-aware forecasts`
- `a742ccd Scan update: 2026-11-30 03:34 UTC`
- `68ce08b Performance update: 2026-11-28 12:46 UTC`
- `6337d26 Scan update: 2026-11-27 10:33 UTC`
- `a70869e Scan update: 2026-11-27 03:34 UTC`
- `2a3d830 Scan update: 2026-11-26 10:33 UTC`
- `4b6c92b Scan update: 2026-11-26 03:33 UTC`
- `999fea8 Scan update: 2026-11-25 10:34 UTC`
- `ccd2bcf Scan update: 2026-11-25 03:33 UTC`
- `6bda163 Scan update: 2026-11-24 10:33 UTC`

## README Excerpt
<div align="center">

# NSE Swing Scanner

**A zero-cost, serverless swing-trade screener for the NSE.**
Seven fail-closed hard gates, one transparent score, and a public track record
that grades the system's own past picks.

[![CI](https://github.com/amitashwinibhagat/nse-swing-scanner/actions/workflows/ci.yml/badge.svg)](https://github.com/amitashwinibhagat/nse-swing-scanner/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB.svg?logo=react&logoColor=white)](https://react.dev/)
[![Vite 8](https://img.shields.io/badge/Vite-8-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev/)
[![Deployed on Netlify](https://img.shields.io/badge/Netlify-live-00C7B7.svg?logo=netlify&logoColor=white)](https://nse-swing-scanner.netlify.app)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-support_this_project-FFDD00.svg?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/amitash)

[![Not investment advice](https://img.shields.io/badge/not_investment_advice-red.svg)](#disclaimer)
[![Not SEBI-registered](https://img.shields.io/badge/not_SEBI--registered_research-red.svg)](#disclaimer)

**[Live dashboard](https://nse-swing-scanner.netlify.app)** ·
[Methodology](docs/methodology.md) ·
[Changelog](CHANGELOG.md) ·
[Contributing](CONTRIBUTING.md) ·
[Security](SECURITY.md)

</div>

---

NSE Swing Scanner runs twice a day on GitHub Actions, screens the **Nifty 500**
against seven hard gates and a soft ranking score, and commits the result as
static JSON. A React dashboard reads that JSON from a CDN. There is no server to
run, no database, no auth, and nothing to pay for — free data sources and free
tiers the whole way down.

It is **not** a black box. Every gate fails closed when a source is unreachable,
every row carries a source-status tag, and a weekly outcome tracker publishes the
forward returns of the system's own past calls — including the bands that *don't*
work.

<div align="center">

> **Reliability note:** GitHub Actions scheduled workflows are **best-effort** and
> have been observed to drift hours late or be dropped entirely during runner
> incidents. The 16:00 IST cron on 2026-07-03 did not fire at all.
> See [Monitoring](#monitoring-healthchecksio--watchdog) for the alerting and
> self-recovery layer.

</div>

## Table of contents

- [Why this architecture](#why-this-architecture-read-before-changing-it)
- [Features](#features)
- [How it works](#how-it-works)
- [The seven hard gates](#the-seven-hard-gates)
- [Track record](#track-record)
- [Quick start](#quick-start)
- [Configuration & secrets](#configuration--secrets)
- [Monitoring (healthchecks.io + watchdog)](#monitoring-healthchecksio--watchdog)
- [Local development](#local-development)
- [Project layout](#project-layout)
- [Testing](#testing)
- [Limitations](#limitations-read-this)
- [Tech stack](#tech-stack)
- [Support this project](#support-this-project)
- [License](#license)

---

## Why this architecture (read before changing it)

Netlify Functions **cannot run the actual scan.** Verified against Netlify's
current docs: synchronous functions cap at 60 seconds, scheduled functions at 30
seconds, and even background functions top out at 15 minutes with no persistent
process support. A full Nifty 500 scan takes far longer than that, thanks to
per-symbol fetches and rate-limit courtesy sleeps — past even the most permissive
Netlify function type.

So the system is split by what each platform is genuinely good at:

| Layer | Runs on | Why |
|---|---|---|
| **Compute** — the scan | **GitHub Actions** | A normal long-lived CI job with no serverless timeout. Free for public repos. |
| **Serving** — the dashboard | **Netlify** | Static h

## Doc: `CHANGELOG.md`
# Changelog

## 1.8.3 — Signal accuracy, penalty recovery, and regime-aware forecasts

### Signal & scoring (`weights-2026-11-v3`)

- **Full `quality_composite` activation**: `backend/fscore.py` now extracts
  `roe`, `opm`, and `de_ratio` from the already-fetched financial statements
  (with negative-equity guards), and `backend/scanner.py` passes them to
  `_score_quality()` instead of `None`. Bumped `fscore` cache key to `:v2`.
- **Aligned `_score_rsi` curve**: Realigned `_score_rsi` with the `[25, 40]`
  gate window (peaking at `[27, 33]`, tapering to `0.6` at `25` and `0.0` at
  `40`), eliminating the inversion where `RSI=40` outscored `RSI=28`.
- **Gap-down capitulation volume**: `backend/technicals.py` now counts
  `Close < prev_Close` alongside `Close < Open` in `volume_surge_factor` and
  reuses `rsi_series`. Bumped technicals cache key to `:v5`.

### Attribution & feedback loop integrity

- **Additive RS penalty recovery**: `snapshot_writer.py` now persists
  `base_score` and `relative_strength_penalty`. `performance.py` and
  `evaluate_feedback.py` recover the true additive penalty on `weights-2026-11-v2+`
  rows instead of misclassifying `mcf > 0.70` as `-8` (+7.0 score inflation) or
  applying `market_factor` multiplicatively in shadow re-scoring.
- **Cross-sectional & regime-split ICs**: `evaluate_feedback.py` now computes
  per-snapshot-date mean rank ICs (Fama-MacBeth) and regime-split ICs
  (`neutral`, `risk_off`, `risk_on`), and reads `BUCKET_ORDER[0]` dynamically
  in `PROMOTION_CHECKLIST`.

### Regime-aware dashboard

- `scanData.js`, `scanPlan.js`, `App.jsx`, and `PerformanceSection.jsx` now
  surface `neutral` vs `risk_off` tracker evidence, warn on `risk_off`
  headwinds, and display `Mean 95% CI` and `Hit rate` in the regime table.

## 1.8.2 — The scheduler fires

A one-shot probe function was deployed and left to run at a real scheduled
minute, to test the fix in 1.8.1 rather than trust it.

| Stage | Observed |
|---|---|
| Netlify scheduled invocation | `11:43:03.973Z` against a `43 11 9 11 *` cron |
| Dispatch to GitHub | HTTP 204, **first attempt**, no retry |
| Workflow queued | `11:43:07Z` (`repository_dispatch`) |
| Resolver | `source=external-scheduler`, `window_utc=10:30`, `skip=false` |
| Scan | `11:43:07Z` → `11:46:16Z`, committed `11:45:47Z` |
| `scan_status.json` | `schedule_source=external-scheduler`, `drift_minutes=75` |
| Live site | 10 passes, 0 degraded gates |

`drift_minutes=75` is a test artefact: the probe delib

[Snapshot excerpt: first 2500 of 67276 chars. The rest is only readable when the local repo is available.]

## Doc: `CONTRIBUTING.md`
# Contributing

Thanks for your interest in improving the NSE Swing Scanner.

## What this project is

A twice-daily Nifty 500 swing-trade screener. The hard gates (F-Score,
delivery value, holdings conviction, T-group, RSI, drawdown) intentionally
fail-closed: if a source is unreachable, the scanner reports the failure
rather than passing the gate.

## What this project is NOT

- Not investment advice, not SEBI-registered research.
- Not a real-time or intraday scanner.
- Not a trading platform or order-routing system.
- Not a substitute for verifying candidate stocks against Screener.in, NSE
  filings, or a SEBI-registered advisor.

## Development setup

```bash
# Backend
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest -q

# Frontend
cd ../frontend
npm install
npm run build
```

## Running a small scan locally

```bash
cd backend
.venv/bin/python scanner.py --sample 5 --sleep 0 \
  --skip-holdings --skip-corporate-actions \
  --output /tmp/scan.json
```

`--skip-holdings` and `--skip-corporate-actions` make the smoke test fast and
network-light. The full scan runs twice daily via GitHub Actions.

## Coding conventions

- Python: standard library typing hints where useful. No new third-party
  dependencies without justification — keep the dependency surface small.
- React: function components, no class components, no global state managers.
  Keep `App.jsx` readable; extract a component if it grows.
- All new external sources should use the `source_status` envelope and
  fail-closed.

## Pull request process

1. Open an issue first for non-trivial changes.
2. Fork the repo and open a PR against `main`.
3. CI must pass: backend pytest, smoke scan, and frontend build.
4. Don't change the gate semantics without updating `docs/methodology.md` and
   the README's Limitations section.

## License

By contributing, you agree that your contributions will be licensed under the
MIT License (see `LICENSE`).


## Doc: `FIXES.md`
# 1.7.0 — What was fixed

Companion to [PROJECT_REVIEW.md](PROJECT_REVIEW.md). Every finding in that
review is addressed below, with the evidence that the fix works.

Validation at time of writing:

```
backend:   314 tests passed (~2s)      pyflakes clean (production code)
           check_cron_consistency     OK
           check_workflows_parse      4/4 valid
           check_workflow_scripts     9/9 ok
           smoke_scan.py              ok (offline, 63 contract fields)
frontend:  32 node --test specs passed  npm run build ok (dist 250 MB -> 14 MB)
live:      120-stock scan -> 3 PASS, 0 degraded gates, 0 CA failures,
           116/120 priced (the 4 are genuine yfinance gaps, not code)
```

Test count by file (`backend/tests/` unless noted; 286 total):

| File | Tests |
|---|---|
| `test_gates.py` | 43 |
| `test_performance.py` | 38 |
| `test_corporate_actions.py` | 28 |
| `test_json_contract.py` | 23 |
| `test_watchdog_check.py` | 17 |
| `test_workflow_guards.py` | 13 |
| `test_evaluate_feedback.py` | 13 |
| `test_surveillance.py` | 11 |
| `test_scan_schedule.py` | 11 |
| `test_cache.py` | 10 |
| `test_bhavcopy.py` | 10 |
| `test_snapshot_writer.py` | 9 |
| `test_yf_retry.py` | 7 |
| `test_write_scan_status.py` | 7 |
| `test_source_status.py` | 7 |
| `test_send_digest.py` | 7 |
| `test_earnings.py` | 7 |
| `test_universe_and_parallel.py` | 6 |
| `test_technicals_nan_rows.py` | 5 |
| `test_adv_math.py` | 5 |
| `test_technicals_math.py` | 4 |
| `test_workflow_scripts.py` | 3 |
| `test_holdings.py` | 2 |
| `frontend/src/utils/*.test.js` | 27 (`npm run test:unit`) |

---

## P0 — broken in production

### 1. Corporate-actions gate zeroed the product (16 scans, 0 picks)

**Two independent bugs, both reproduced before fixing.**

| Bug | Evidence | Fix |
|---|---|---|
| Endpoint called without `index`/`from_date`/`to_date`. NSE answers `200` + body `Missing index`, so `resp.json()` raised and the adapter reported `source_failed` forever. | Live curl: `200 /api/corporates-corporateActions` → `Missing index`; with params → a 58-row JSON array. | `NSE_CA_ENDPOINT` + explicit `index=equities&from_date=DD-MM-YYYY&to_date=DD-MM-YYYY`; date window is `[today-3d, today+lookahead]`. |
| `datetime.fromisoformat("06-Nov-2026")` raises, so *every* row was skipped and `_has_excluded_action_within` always returned `False` — the gate would have silently passed a split on the day it happened. | Direct call returned `False` for an ex-date of that same day. | `parse_action_d

[Snapshot excerpt: first 2500 of 17599 chars. The rest is only readable when the local repo is available.]

## Doc: `PRODUCT.md`
# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary customer: the retail Indian swing trader.** Someone with a modest
  trading account who wants a small, trustworthy shortlist of NSE candidates
  and the entry, stop, size and reasoning to act on them — without doing the
  screening or trusting a black box. Uses the dashboard on phone and desktop,
  twice a day.
- **Operator (DataDab LLP).** Runs the scanner, watches scan health and source
  status, and tunes scoring weights through the weekly feedback report.

## Product Purpose

A zero-cost, serverless NSE swing screener that evaluates the Nifty 500 against
seven fail-closed hard gates and a transparent soft score, then publishes the
result as static JSON that a static React dashboard reads. It exists to make a
disciplined, honest shortlist cheap to produce and easy to act on. Success means
the customer can decide in minutes, and the system's own history shows whether
its calls worked.

## Positioning

Not another screener. Its mechanism is **hard gates that fail closed + a soft
score + a public outcome tracker that scores the system's own past picks**.
Bands that do not work are demoted and labeled (e.g. the 55–60 band is shown as
negative at T+5), not hidden. A neighboring screener could copy the gates; it
could not truthfully copy a self-auditing track record.

## Operating Context

- GitHub Actions runs the scan twice daily and commits `latest_scan.json`,
  `scan_status.json`, dated snapshots and `performance.json`.
- Netlify serves a static React frontend (no auth, no database, no live API).
- A watchdog plus healthchecks.io monitor cron drift; GitHub Actions scheduling
  is best-effort and has been observed hours late or dropped.
- Data sources: yfinance (price, volume, ADV, F-Score, P/E), Screener.in
  (shareholding), NSE bhavcopy and NSE corporate filings (best-effort). The
  bhavcopy path falls back to a yfinance traded-value proxy when NSE is blocked.
- The customer checks the dashboard on phone and desktop; the operator reads
  workflow logs and the weekly feedback report.

## Capabilities and Constraints

- Nifty 500 universe; seven hard gates; 0–100 soft score; ATR-based entry zone,
  stop and two targets.
- Free data and free hosting are product constraints, not preferences: no paid
  feeds, no always-on server, no per-user cost.
- Every external fetch returns a source-status envelope; gates fail closed when
  a required source is unavailable.
- The scan

[Snapshot excerpt: first 2500 of 4394 chars. The rest is only readable when the local repo is available.]
