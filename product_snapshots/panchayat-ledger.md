# Product Snapshot: Panchayat Ledger (`panchayat-ledger`)

- **Stage:** public-interest
- **URL:** unspecified
- **Tagline:** Free public-interest MGNREGA Stage I wage-paperwork scoreboard across 225 gram panchayats in Jharkhand.
- **Detected Stack:** Python

## Notes
Non-commercial public good (grant-funded ambition). Explicitly notes it measures Stage I paperwork, not bank disbursement.

## Manifest Metadata
```json
{
  "pyproject_toml": {
    "name": "panchayat-ledger",
    "version": "0.1.0",
    "description": "A panchayat-level account of whether public money is arriving on time, and whether the ground is changing.",
    "dependencies": [
      "requests>=2.31",
      "beautifulsoup4>=4.12",
      "python-dateutil>=2.8",
      "pandas>=2.0",
      "pyarrow>=14.0"
    ]
  }
}
```

## Documentation Files
- `AGENTS.md`
- `README.md`
- `requirements.txt`
- `docs/.DS_Store`
- `docs/05-what-i-would-build.md`
- `docs/data-dictionary.md`
- `docs/data-sources.md`
- `docs/decisions.md`
- `docs/methodology.md`
- `docs/build-log/2026-10-26-mgnrega-feasibility.md`
- `docs/research/01-pitch-brief.md`
- `docs/research/02-deliverability-assessment.md`
- `docs/research/03-buildable-without-permission.md`
- `docs/research/04-policy-re-read-corrections.md`
- `docs/source/jharkhand-ai-policy-2026-DRAFT.pdf`
- `docs/source/mgnrega-timely-payment-strategy-2018.pdf`
- `docs/source/mgnrega-timely-payment-strategy-2018.txt`
- `site/.vercel/README.txt`
- `site/downloads/README.md`

## Recent Commits
- `dfd6ade data refresh: 2026-11-22`
- `9165b29 data refresh: 2026-11-21`
- `726a415 data refresh: 2026-11-15`
- `e4e5ab8 data refresh: 2026-11-14`
- `a96bdd8 data refresh: 2026-11-13`
- `19ccddc feat: make constituency views shareable`
- `40f7f71 feat: publish Lohardaga constituency ledger`
- `c67c73b fix: clarify map summary labels`
- `6fd1d8c fix: simplify homepage explanation`
- `558393c feat: add simple block trend map`

## README Excerpt
# Panchayat Ledger

A panchayat-level public record of how MGNREGA wage paperwork moves through Stage I, whether the ground is measurably changing, and where the evidence is still incomplete.

**Coverage:** Gumla (159 gram panchayats) and Lohardaga (66 gram panchayats), Jharkhand — four complete financial years each
**Status:** Week 1–2 — wage layer complete (225 panchayats, 100% reconciled); ground layer built, change detection not yet resolvable
**Started:** 26 October 2026

> **Where the build actually stands.** The wage layer is no longer a plan.
>
> **The wage layer is done, and has four years behind it.** Panchayat-level
> payment delay across **225 panchayats**, every district-year reconciling
> **exactly** to its own total — ten of ten district-years at 100%, 2.99 M
> transactions over four complete years.
> [Gumla](data/processed/gumla_panchayat_delays.csv) ·
> [Lohardaga](data/processed/lohardaga_panchayat_delays.csv) ·
> [trends](data/processed/panchayat_trends.csv)
>
> **The trend is the finding: delay moves by block, not by panchayat.**
> Palkot 7 worsening / 0 improving, Dumri 0 / 9. A one-year table showed
> scattered outliers; four years show four blocks moving together — which makes
> delay addressable rather than idiosyncratic.
>
> **Stage II cannot be joined.** The FTO→bank-credit half is district-level only
> (per-FTO detail is 401-blocked), counts FTOs rather than transactions, and its
> `>15` bucket is a response backlog rather than a delay distribution. So
> "how long did a worker wait" is still unanswerable from open data — stated as
> a limit of the source, not worked around.
>
> **The ground layer runs but cannot yet claim change.** Sentinel-2 read
> remotely from Planetary Computer, cloud-masked, median-composited per dry
> season — ten seasons on a test tile, support 78–100%. Per-pixel Theil–Sen now
> runs at 100% pixel coverage and gives +0.0077 NDVI/yr pooled — but the eras
> either side of the **2022 processing-baseline change disagree** (+0.019/yr
> before, −0.006/yr after). A pooled slope would measure the discontinuity, so
> **no change is published**. The earlier "817 ha loss" figure was withdrawn.
>
> Four things changed the plan along the way, all measured rather than assumed:
> 1. **The portal is the binding constraint** — opaque session-bound tokens,
>    ~25–50% 401s, hard throttles ([D-010](docs/decisions.md), [build log](docs/build-log/2026-10-26-mgnrega-feasibility.md)).
> 2. **Three district code systems, not two** — MGNREGA `03`, LGD `331`,
>    Census `366`, and the MGNREGA ordinal is the key all wage records use
>    ([D-013](docs/decisions.md)).
> 3. **Panchayat data is reachable through R14.5's drill-down**, not through
>    the report pages the plan assumed — state → district → block → panchayat,
>    following entity names as links.
> 4. **R14.5 is Stage I only.** It measures muster roll → FTO signature (T+8),
>    not payment to the worker. The 15-day statutory clock spans Stage I *and*
>    Stage II (T+9–15), and no published report joins them
>    ([D-015](docs/decisions.md)).

---

## What this is

Three questions, answered per gram panchayat:

1. **How quickly is wage paperwork moving?** R14.5 records Stage I from muster-roll closure to FTO signature. It does not show bank credit or answer the 15-day question.
2. **Is the ground changing?** Ten years of satellite — forest cover, surface water, built-up area, night-time lights.
3. **Where is the evidence incomplete?** Wage records and ground measures are kept separate until both can be measured with comparable uncertainty.

Everything is built from openly available data. No MOU, no RTI, no departmental permission, no government partner required.

---

## Documents

| Document | What it covers |
|---|---|
| [01 — Pitch brief](docs/research/01-pitch-brief.md) | The five original ideas, the political map of Jharkhand, funding levers (MPLADS, DMF, IndiaAI), sequencing |
| [02 — Deliverability assessment](docs/research/02-deliv

## Doc: `AGENTS.md`
# AGENTS.md

Working guide for Panchayat Ledger. Read this before changing data, analysis,
site copy, or deployment.

## Project

Panchayat Ledger is a static public site about MGNREGA wage-processing records
for 225 gram panchayats in Gumla (159) and Lohardaga (66), Jharkhand.

- Live site: https://site-kappa-dusky-57.vercel.app
- Repository: https://github.com/amitashwinibhagat/panchayat-ledger
- Deployable files: `site/` (static HTML, CSS, JS, downloads; no server)
- Public rules and rationale: `docs/decisions.md`; read D-005, D-006, D-011,
  D-015, and D-024 before making a judgement call.

## Non-negotiable evidence rule

`breach_share` measures **Stage I paperwork time**, not time to payment.
R14.5 ends when the second signatory signs the FTO (deadline T+8). Stage II,
from FTO signature to bank credit, is absent. The worker's 15-day clock spans
both stages.

Therefore:

- Never claim 15-day compliance or non-compliance.
- Never say a 0–8-day record proves the worker was paid quickly.
- Keep the Stage I / bank-credit caveat close to public findings.
- `blocked`, `withheld`, `no_payments`, and missing values are unknown, not
  zero. Never render them as good performance.
- Do not imply theft, intent, or causation. Findings are associations or
  comparisons unless evidence supports more.
- The withdrawn satellite result and “817 ha NDVI loss” must not return.

If a change could make a reader conclude that a district did or did not pay
wages on time, stop and check `src/panchayat_ledger/stages.py` and D-015.

## Commands

The venv uses Python 3.12 and is not on PATH. The package is not installed;
use `PYTHONPATH=src`.

```bash
# one-time setup
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt

# normal checks and builds
make test       # hermetic tests; no network
make all        # tables -> trends -> statewide lookup -> site -> tests
make site       # rebuild statewide lookup and site
make deploy     # ship to Vercel; requires login/token

# direct Python commands
PYTHONPATH=src .venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python scripts/build_site.py
```

Do not run collection from CI. The MGNREGA portal is reachable locally in
India but returns 401 from GitHub runners. Collection is local; committed data
is rebuilt, tested, and deployed by CI.

## Data flow and ownership

```text
MGNREGA portal -> collection -> data/processed/*.jsonl
                -> build gates -> data/processed/*.csv
               

[Truncated at 2500 characters]

## Doc: `requirements.txt`
requests>=2.31
beautifulsoup4>=4.12
python-dateutil>=2.8
pandas>=2.0
pyarrow>=14.0
numpy>=1.26
pystac-client>=0.8
planetary-computer>=1.0
rasterio>=1.3
rioxarray>=0.15
xarray>=2024.1
pytest>=8.0


## Doc: `docs/05-what-i-would-build.md`
# What I Would Build

**A single public product: the Panchayat Ledger — a panchayat-level account of whether money is arriving, whether the ground is changing, and where those two things disagree.**

Everything else in this folder is a menu. This is the order.

---

## 1. Why this, and not the other four

The five pitched ideas each fail a different test:

| Idea | Why I would not build it first |
|---|---|
| **Bhasha Setu** | Needs a Kurukh/Kharia speech corpus that does not exist. 12–18 months before one user can speak to it |
| **AI Skills Lab** | Not a software project. Needs an operator, a trainer, a placement pipeline. Not yours to deliver |
| **War room** | Invisible to everyone who matters, dies when the DM transfers |
| **Bauxite monitor** | Excellent, and part of this — but too narrow to carry a relationship on its own |
| **Dropout model** | Block-level only without departmental data; the interesting version is walled |

The Ledger subsumes the bauxite monitor as one layer, needs nothing from anyone, and produces a number a politician can say out loud.

---

## 2. The three questions it answers, per panchayat

For each of Gumla's 159 and Lohardaga's 66 gram panchayats:

**1. Is money reaching people on time?**
MGNREGA mandates wage payment within 15 days. The portal publishes payment dates at muster-roll level. Nobody aggregates it. You will.

**2. Is the ground actually changing?**
Satellite, ten years: forest cover, surface water, built-up area, and night-time light intensity. All free, all open, all independent of the state.

**3. Where do those two disagree?**
Rank panchayats by *spend* against *change*. The top-right is money that worked. The bottom-right is money that did not. That gap is the entire product.

---

## 3. Why it is dependency-free

| Layer | Source | Permission needed |
|---|---|---|
| Wages, work, employment | `nrega.nic.in` — public to panchayat level | None |
| Forest, water, built-up | Sentinel-2 (10 m) + Sentinel-1 SAR | None (Copernicus open licence) |
| Night-time lights | VIIRS monthly composites (NOAA/EOG) | None |
| Population, SC/ST, literacy | Census 2011 | None |
| Panchayat boundaries | Census / OpenStreetMap | None |
| Scheme spend | eGramSwaraj, state budget docs | None |

No MOU. No sandbox. No RTI. No minister. You could start this evening.

---

## 4. The honest technical correction

I was too optimistic in the earlier notes about verifying individual assets from space. At 10 m resolution:

| Claimed asset

[Truncated at 2500 characters]
