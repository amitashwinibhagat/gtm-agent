# Product Snapshot: EntryLedger (`entryledger`)

- **Stage:** launched
- **URL:** https://entryledger.shop
- **Tagline:** AP GST supplier invoice extraction and validation for Indian manufacturers (₹1.40/page flat; ₹1.20/page >40k/mo).
- **Detected Stack:** unknown
- **Source Git SHA:** `40f8aea148d5a787970a0182e7545742d8c45251`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Checks arithmetic, GSTIN checksum, and tax consistency; flags exceptions to humans. Does not post directly into Tally/Busy/Zoho/SAP; outputs clean batch files; not GST-registered.

## Compliance Rules
- GST/tax: never guarantee filing accuracy, refunds, penalty avoidance, or compliance outcomes; it assists bookkeeping, it does not replace a CA.
- Do not claim GSTN/government endorsement or certification unless documented in the repo.

## Documentation Files
- `DESIGN.md`
- `PRODUCT.md`
- `README.md`
- `app/entryledger/validators/data/MANIFEST.md`
- `app/entryledger/validators/data/hsn_codes.txt`
- `app/fixtures/external_db_sample.txt`
- `app/fixtures/external_db_unique.txt`
- `app/fixtures/injection/README.md`
- `app/fixtures/margin_scheme/used_car_12pct.txt`
- `app/fixtures/margin_scheme/used_machinery_18pct.txt`
- `app/fixtures/rupee_glyph/text/bos_ocr.txt`
- `app/fixtures/rupee_glyph/text/bos_plain.txt`
- `app/fixtures/rupee_glyph/text/bos_rs.txt`
- `app/fixtures/rupee_glyph/text/bos_rupee.txt`
- `app/fixtures/rupee_glyph/text/invoice_ocr.txt`
- `app/fixtures/rupee_glyph/text/invoice_plain.txt`
- `app/fixtures/rupee_glyph/text/invoice_rs.txt`
- `app/fixtures/rupee_glyph/text/invoice_rupee.txt`
- `app/fixtures/text/broken_missing_line_tax_00_text.txt`
- `app/fixtures/text/broken_swapped_gstin_digits_00_text.txt`
- `app/fixtures/text/broken_wrong_total_00_text.txt`
- `app/fixtures/text/busy_00_text.txt`
- `app/fixtures/text/busy_01_text.txt`
- `app/fixtures/text/letterhead_00_text.txt`
- `app/fixtures/text/letterhead_01_text.txt`
- `app/fixtures/text/multirate_00_text.txt`
- `app/fixtures/text/multirate_01_text.txt`
- `app/fixtures/text/sample_invoice_text.txt`
- `app/fixtures/text/tally_00_text.txt`
- `app/fixtures/text/tally_01_text.txt`
- `app/fixtures/text/thermal_00_text.txt`
- `app/fixtures/text/thermal_01_text.txt`
- `app/fixtures/valid_gstin/v01.txt`
- `app/fixtures/valid_gstin/v02.txt`
- `app/fixtures/valid_gstin/v03.txt`
- `app/fixtures/valid_gstin/v04.txt`
- `app/fixtures/valid_gstin/v05.txt`
- `app/fixtures/valid_gstin/v06.txt`
- `app/fixtures/web_real/README.md`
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

## Recent Commits
- `40f8aea fix(site,app): align /validation scan & GSTIN, site honesty, company GSTIN check, meter, and settings`
- `044dd08 fix(supplier-checks): harden comparator, API limits, privacy/copy, and AGENTS.md`
- `24875cd Publish Supplier Bill Checks early access`
- `75d4bf9 Add workspace-gated supplier bill checks and staging qualification`
- `00585e7 copy(site): update hosting disclosures to Google Cloud Mumbai (asia-south1)`
- `b26c90b copy(site): remove AI-giveaway phrasing from core website pages`
- `eb9be72 fix(site): style prepaid packs table on /pricing`
- `fbf8716 feat(pricing): tiered prepaid page packs (₹1.25–₹3.00/page, all-in)`
- `514b2a8 docs(AGENTS): correct stale facts — deploy/ toolchain, test counts, ship preflight, old box state`
- `c085010 docs: old VM deactivated (stopped, disk and IP retained) after the Mumbai migration`

## README Excerpt
# EntryLedger

AP invoice extraction for Indian manufacturers: scanned supplier invoice in →
validated checked entries out. ₹1.40/page, flat —
all-in. **We are not GST-registered**, so no GST is charged or shown on our own
fee and we cannot issue a tax invoice; see `/terms`.

## The one-liner for buyers

"Your scanned supplier invoices become checked entries and a register batch —
and nothing enters your books unless it passes GST checksum and arithmetic
validation or a human confirmed it. We do not post into your ledger."

## Docs

- [`docs/product/PRD.md`](docs/product/PRD.md) — problem, solution, MVP scope, non-goals, success metrics (historical; superseded in part by self-serve)
- [`docs/engineering/ARCHITECTURE.md`](docs/engineering/ARCHITECTURE.md) — technical blueprint: stack, pipeline, tradeoffs, risks
- [`docs/product/POSITIONING_2026-10-19.md`](docs/product/POSITIONING_2026-10-19.md) — current positioning: checked entries, not ledger import
- [`docs/engineering/PROJECT_REVIEW_2026-10-19.md`](docs/engineering/PROJECT_REVIEW_2026-10-19.md) — the 2026-10-19 review and its fixes

## Pipeline (short form)

1. **Ingest** — upload or email-in; PDFs and images are rendered page by page
   (`extraction/preprocess.py`).
2. **Extract** — production model is `deepseek-v4.1-flash` via the `deepseek`
   adapter (OpenDesign gateway), with `gemini-3.5-flash-lite` as the emergency
   fallback (`extraction/vlm.py`); the OCR rung is pluggable too. Adapters also
   cover Cloudflare, OpenAI-compatible endpoints, Anthropic and a mock.
3. **Normalize** — model output parsed defensively (fenced JSON, Indian
   amounts `Rs. 1,00,000/-`, DD/MM/YYYY dates) into the canonical Invoice.
4. **Validate** — GSTIN checksum · HSN format · arithmetic closure · party and
   regime consistency → AUTO-EXPORT or NEEDS_REVIEW with reasons.
5. **Export** — register/XLSX/CSV/JSON batches plus an optional Tally XML
   preview; nothing is posted into a ledger.

## Status

- **Self-serve product.** Open signup at `/signup`, prepaid page packs, review
  console, retained batches, account recovery. The old pilot offer was retired
  2026-09-16; `/pilot` redirects to `/signup`.
- **Validation spine: working.** `app/entryledger/` — GSTIN mod-36 checksum,
  HSN directory (shadow by default), arithmetic closure, party/regime checks,
  routing verdicts. 883 tests on the zero-dependency core, 557 on the Django
  service: `cd app && python3 -m unittest discover -s tests`.
- Demo: `cd app && python3 -m entryledger.cli validate fixtures/sample_invoice.json`
- Full pipeline demo: `cd app && python3 -m entryledger.cli extract fixtures/sample_invoice.pdf --vlm mock`
- **Real extraction:** `VLM_ADAPTER=deepseek`, `VLM_BASE_URL=https://amr-link.open-design.ai/v1`,
  `VLM_MODEL=deepseek-v4.1-flash`, `VLM_API_KEY` in the gitignored `.env` (or
  `deploy/env` on the box). `VLM_ADAPTER=gemini` + `GEMINI_API_KEY` is the
  fallback path. Smoke with `python3 scripts/vlm_probe.py --api deepseek`.
  Evidence: `docs/engineering/INJECTION_PROBE_2026-11-02.md` and
  `docs/research/gemini_flashlite_eval.md`.
- **Service layer:** `service/` is the Django REST API (invoices, review queue,
  confirm/correct, billing, jobs); `web/` is the Next.js review console; both
  run against the same origin in production. Local run steps:
  `docs/engineering/HANDOFF.md`.


## Doc: `DESIGN.md`
---
name: EntryLedger
description: Scanned GST invoices in, checked entries out — a well-kept Indian ledger, not a SaaS template.
colors:
  ink: "#16211c"
  ink-2: "#3d4a44"
  ink-3: "#606d67"
  ink-4: "#93a09a"
  ledger: "#1d6f4f"
  ledger-deep: "#14523a"
  ledger-bright: "#2a8c66"
  ledger-soft: "#e4efe9"
  stamp-red: "#b3402f"
  stamp-soft: "#f9e9e5"
  paper: "#faf8f3"
  paper-deep: "#f4f1e9"
  chrome: "#f2f1ec"
  rule: "#d8d6cd"
  rule-soft: "#e8e6de"
  on-ink: "#dce5df"
  on-ink-2: "#a9bab2"
  on-ink-3: "#8fa39a"
  pass: "#57b98c"
  pass-bright: "#6ec9a2"
  fail: "#e0705f"
typography:
  display:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "clamp(37px, 1.7rem + 2.9vw, 57px)"
    fontWeight: 700
    lineHeight: 1.04
    letterSpacing: "-0.028em"
  headline:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "clamp(25px, 1.36rem + 1vw, 33px)"
    fontWeight: 700
    lineHeight: 1.13
    letterSpacing: "-0.024em"
  title:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.018em"
  body:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "IBM Plex Mono, ui-monospace, monospace"
    fontSize: "11px"
    fontWeight: 600
    letterSpacing: "0.12em"
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
spacing:
  1: "4px"
  2: "8px"
  3: "12px"
  4: "16px"
  5: "22px"
  6: "32px"
components:
  button-primary:
    backgroundColor: "{colors.ledger}"
    textColor: "#ffffff"
    rounded: "7px"
    padding: "9px 16px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.ledger-deep}"
  button-ghost:
    backgroundColor: "#ffffff"
    textColor: "{colors.ink-2}"
    rounded: "7px"
    padding: "9px 16px"
  stamp-pass:
    backgroundColor: "{colors.ledger-soft}"
    textColor: "{colors.ledger}"
    rounded: "{rounded.sm}"
    typography: "{typography.label}"
  stamp-fail:
    backgroundColor: "{colors.stamp-soft}"
    textColor: "{colors.stamp-red}"
    rounded: "{rounded.sm}"
    typography: "{typography.label}"
---

# Design System: EntryLedger

## Overview

**Creative North Star: "The Well-Kept Ledger"**

A modern rendering of an Indian accounts ledger — paper, green-black ink, rulings, perforations, rubber stamps — not retro pastiche. The console is furniture a clerk works in all day; marketing is the same book opened to the title pa

[Snapshot excerpt: first 2500 of 11081 chars. The rest is only readable when the local repo is available.]

## Doc: `PRODUCT.md`
# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

**Daily user (product UI is for this person):** AP clerk / data-entry operator at a mid-size Indian manufacturer. High volume, time-pressured, repetitive. Success is invoices/hour. Typical machine: 1366×768 laptop in a noisy accounts office, sometimes a shared desktop. Not a software enthusiast; does not read docs; learns by doing. Reads numbers, not paragraphs. Trust is earned by showing the source document.

**Buyer (does not drive console UX):** CFO / Accounts Head / factory owner. A ledger such as Tally Prime, Busy, Zoho Books or Marg is the system of record, paper-heavy suppliers, roughly ₹50Cr–₹1000Cr turnover. Buys the promise that nothing wrong reaches the books.

**Job to be done:** turn a stack of scanned supplier invoices into checked entries without letting a wrong GSTIN or a broken total into the books.

## Product Purpose

EntryLedger takes scanned GST supplier invoices (photocopies, phone photos, skewed PDFs — not clean digital originals) and produces validated, checked entries plus a register file and manifest. It does not post into a ledger.

It exists because manual keying is slow and GST filing errors are expensive (lost ITC, notices). Success is a high straight-through rate on the customer’s own paper, with failures blocked and explained, never guessed into the books. There is no published accuracy guarantee; copy reports measured behaviour and its limits.

## Positioning

The mechanism a neighbouring extraction tool cannot truthfully copy: **GST-native validation as the product.** GSTIN mod-36 checksum, HSN directory, arithmetic closure (lines → taxable → tax → total), regime consistency, party identity. Pass → export. Fail → a human with the scan and the reason. “Nothing wrong reaches the books” is a gate, not a model-accuracy slogan.

Second, equally binding: **ERP-agnostic workflow.** The batch is a register file and manifest the customer’s team takes into its own ledger (Tally Prime, Busy, Zoho Books, Marg, SAP, Excel). Tally XML is an optional preview, not an import-qualified connector. The product is not a new accounting UI.

## Operating Context

- System of record: the customer’s ledger (Tally Prime is common, not required).
- Documents: GST tax invoices, often multi-page, often degraded scans.
- Ritual: AP clerk keys or reviews a queue; CFO cares at filing time. Downloading a batch does not post entries anywhere.
- Surfaces in this repo: `site/` stati

[Snapshot excerpt: first 2500 of 5748 chars. The rest is only readable when the local repo is available.]
