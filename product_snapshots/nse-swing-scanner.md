# Product Snapshot: NSE Swing Scanner (`nse-swing-scanner`)

- **Stage:** experimental-free
- **URL:** https://nse-swing-scanner.netlify.app
- **Tagline:** Zero-cost serverless Nifty 500 swing-trade screener with 7 fail-closed gates and a public track-record report card.
- **Detected Stack:** unknown

## Notes
Free experimental product; publishes 5/10/20-day outcomes including losses. Not investment advice / not a registered research analyst.

## Documentation Files
- `AGENTS.md`
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- `FIXES.md`
- `PRODUCT.md`
- `PROJECT_REVIEW.md`
- `README.md`
- `SECURITY.md`
- `.commandcode/taste/taste.md`
- `.commandcode/taste/taste/taste.md`
- `.impeccable/critique/2026-09-08T13-46-01Z__frontend-src-app-jsx.md`
- `backend/README.md`
- `backend/requirements-dev.txt`
- `backend/requirements.txt`

## Recent Commits
- `29749aa docs: bring AGENTS.md up to date with the 1.8.2 scoring + scheduler pass`
- `f353606 test: remove the scheduler probe after a successful live run`
- `f8630ed Scan update: 2026-11-09 11:45 UTC`
- `e5b5909 test: one-shot scheduler probe at 11:43 UTC (+ client_payload.force)`
- `538834f docs: sync AGENTS.md, backfill the missing W45 digest, fail loudly on band drift`
- `52ca268 fix digest bands, split the payload, correct the public methodology page`
- `8c70c8a tracker: re-score history onto the current score scale`
- `394b459 Scan update: 2026-11-09 10:32 UTC`
- `e8d6394 scheduler: use the repository_dispatch endpoint`
- `af1eb6b Scan update: 2026-11-09 07:24 UTC`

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

## Doc: `AGENTS.md`
# AGENTS.md — NSE Swing Scanner

> Operational reference for any agent (Kilo, Cursor, human) working on this
> codebase. README.md is user-facing; this file is the technical contract.
> Last updated: 2026-11-09 (1.8.2 scoring + scheduler pass, verified live).

## Project Overview

Hosted dashboard for an NSE/BSE swing-trade screener. Twice daily, a GitHub
Actions workflow runs a Python scanner that evaluates Nifty 500 stocks
against 7 hard gates and a soft ranking score, then commits the result to
the repo. Netlify serves a static React frontend that reads the committed
JSON. Zero always-on servers, zero hosting cost (free tiers).

```
GitHub Actions cron ──► scanner.py ──► frontend/public/data/*.json
                                                  │
                                                  ▼
                                  Netlify (static React frontend)
                                                  │
                                                  ▼
                                              end users
```

**Live:** https://nse-swing-scanner.netlify.app
**Repo:** https://github.com/amitashwinibhagat/nse-swing-scanner

## Architecture & Data Flow

```
┌──────────────────────────────────────────────────────────────────────────┐
│ GitHub Actions  (ubuntu-latest, Python 3.11)                            │
│                                                                          │
│  scan.yml (punctual: Netlify scheduler 03:30 + 10:30 UTC, Mon–Fri;      │
│            GitHub cron 03:30 + 10:30 UTC as fallback)                    │
│    │                                                                     │
│    ├── fetch_universe(NIFTY500)             # backend/universe.py       │
│    ├── fetch_surveillance_list()            # backend/surveillance.py    │
│    ├── fetch_bhavcopy()                     # backend/bhavcopy.py        │
│    │      └── NSE → yfinance proxy → BSE   (multi-provider chain)      │
│    ├── compute_nifty50_context()            # backend/technicals.py      │
│    │                                                                     │
│    └── ThreadPoolExecutor(workers=4, sleep=0.5) → per-stock evaluation:           │
│           ├── fetch_holdings()              # backend/holdings.py       │
│           ├── lookup_corporate_actions()    # indexed shared CA payload  │
│           ├── compute_technicals()          # backend/technicals.py      │
│           ├── compute_fscore()              # backend/fscore.py       

[Truncated at 2500 characters]

## Doc: `CHANGELOG.md`
# Changelog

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

`drift_minutes=75` is a test artefact: the probe deliberately forced a re-run of
the already-covered 10:30 window at 11:43. A normal tick fires seconds after
its window. The probe has been removed.

### Added

- `client_payload.force` bypasses duplicate suppression for a deliberate re-run
  while keeping window attribution, so a forced run is still reported as
  `external-scheduler` with an honest drift rather than being relabelled
  "manual". Exposed as `runScheduledWindow(window, { force: true })` and
  `GH_PAYLOAD_FORCE` in the workflow.

## 1.8.1 — Re-score history, and the scheduler that never fired

### Why

Two problems surfaced after 1.8.0 shipped, both from checking the live system
rather than the tests.

**1. The punctual scheduler had never delivered a single run.**

It fired on time on every tick — the function logs show `03:30:40`,
`10:30:37` — and failed every time with HTTP 422:

```
dispatch-scan: giving up dispatching window 03:30 after 3 attempts
Error: HTTP 422
{"message":"Invalid request. \"client_payload\" is not a permitted key."}
```

`dispatch-scan.mjs` posted to `/actions/workflows/scan.yml/dispatches`, which is
the **workflow_dispatch** endpoint: it takes `ref` and `inputs` and rejects
`client_payload`. Only `/repos/{owner}/{repo}/dispatches` — the
**repository_dispatch** endpoint — accepts it. Verified against the live API:
the first returns 422 for that body, the second returns 204 and queues a run
immediately. The retry loop then burned three attempts on a permanent error and
logged a generic "status 422", so GitHub's actual explanation never reached a
human.

Fixed: correct endpoint, `event_type: "scheduled-scan"`, and 422 added to the
non-retryable set with GitHub's message surfaced.

**2. The band series was mixing two score scales.**

Snapshots persist the `swing_

[Truncated at 2500 characters]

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

[Truncated at 2500 characters]
