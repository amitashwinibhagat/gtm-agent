# Product Snapshot: Panchayat Ledger (`panchayat-ledger`)

- **Stage:** public-interest
- **URL:** unspecified
- **Tagline:** Free public-interest MGNREGA Stage I wage-paperwork scoreboard across 225 gram panchayats in Jharkhand.
- **Detected Stack:** Python
- **Source Git SHA:** `2cfed10f268d21f4a92edcbba78d21ee1c756013`
- **Synced At:** 2026-12-01T09:54:50Z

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
- `README.md`
- `requirements.txt`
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
- `site/downloads/README.md`

## Recent Commits
- `2cfed10 data refresh: 2026-11-28`
- `dfd6ade data refresh: 2026-11-22`
- `9165b29 data refresh: 2026-11-21`
- `726a415 data refresh: 2026-11-15`
- `e4e5ab8 data refresh: 2026-11-14`
- `a96bdd8 data refresh: 2026-11-13`
- `19ccddc feat: make constituency views shareable`
- `40f7f71 feat: publish Lohardaga constituency ledger`
- `c67c73b fix: clarify map summary labels`
- `6fd1d8c fix: simplify homepage explanation`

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

## Doc: `docs/build-log/2026-10-26-mgnrega-feasibility.md`
# Build log

Reverse-chronological. What was actually run and what the site actually did,
as opposed to what the documentation says it does. Evidence for the
methodology page, and a warning to whoever picks this up next.

---

## 2026-10-26 — Feasibility spike: MGNREGA wage ledger

**Question:** can the 15-day wage-timing layer be built from the portal, as
decision D-003 assumes? **Answer: yes in principle, but the portal is the
binding constraint on the whole project.** Everything below was measured
against the live site today.

### 1. The portal has been rebuilt and every link is opaque

The legacy clean URLs are gone. `netnrega/home.aspx` returns 404 on every
host. The live entry point is `nrega.dord.gov.in`, which redirects to
`Netnrega/MGNREGA_new/Nrega_home.aspx`, and the data pages sit on
`mnregaweb2.dord.gov.in/netnrega/`.

Every navigation link is now an opaque token:

```
Homedist.aspx?payload=VF7pfmRUb2xyZhg9NbAc37vxmuOy8VCrA0x31n-VTA5lyyBXkg...
```

Tokens are bound to the session that received them. They cannot be cached,
shared between workers, or queued for later. **This rules out the obvious
parallel-scraper design**: you cannot discover 225 panchayat URLs and fan out.
Every page has to be walked to, in one continuous session, one after another.

### 2. Roughly half of all navigations fail with HTTP 401

The failure body is a 39-byte JSON document:

```json
{"code":"401","message":"Unauthorized"}
```

Measured behaviour, over repeated controlled trials:

| Observation | Result |
|---|---|
| Success rate per navigation | ~50% (later degrading to 0% under sustained load) |
| Retrying the same URL in the same session | Never recovers — 12/12 failures |
| Retrying in a **fresh** session | Recovers roughly half the time |
| Slowing down to one request per 12s | **No improvement** — so not classic rate limiting |
| Pinning the `X-Oracle-BMC-LBS-Route` cookie | Slightly better, not reliable |
| Full browser headers (`Sec-Fetch-*`, `Referer`) | Necessary; without them, near-total failure |

The per-hop failure compounds: a 4-hop path (state → district → block →
panchayat → report) succeeds **about 6%** of the time per attempt, so the only
workable strategy is to replay the entire path in a fresh session and keep
going until one run survives. That is what `Navigator.walk` does.

### 3. There is a hard throttle that outlasts the session

After roughly 25–40 navigations from one IP, success goes to 0% and stays
there for several minutes, regardless of

[Snapshot excerpt: first 2500 of 62424 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/research/01-pitch-brief.md`
# AI Project Ideas for Jharkhand — Pitch Brief (v4)

**Prepared for:** A pitch routed through the Hon'ble MP, Lohardaga (ST) — Sukhdeo Bhagat, INC
**Constituency:** All of Gumla + Lohardaga districts, part of Ranchi (Mandar). ST-reserved.
**Revised:** 26 October 2026 — *v4. The Oraon constraint has lifted. Lohardaga is back in play.*

---

## 0. What changed from v3, and why

v3 assumed Oraon's rivalry forced a retreat to Gumla. **That assumption no longer holds, and the evidence is specific rather than impressionistic.**

In January 2026, on the **PESA rules** (Panchayats Extension to Scheduled Areas), Oraon broke with his own party — telling an internal Congress meeting he would stand "with the community" against the party line if tribal concerns were ignored. What happened next is the useful part:

- **No other Congress MLA or MP backed him.** He stood alone.
- The **state Congress leadership publicly praised the PESA rules** as being in the state's interest.
- **Your uncle was named among those who publicly counted the merits of the notification** — the opposite corner, and the winning one. ([Dainik Jagran, 8 Jan 2026](https://www.jagran.com/jharkhand/ranchi-jharkhand-congress-pesa-conflict-rameshwar-oraon-isolated-40100854.html))
- Oraon has been **dropped from the cabinet** and **summoned by the ED** in the liquor policy case ([TOI](https://timesofindia.indiatimes.com/city/ranchi/ex-minister-oraon-appears-before-ed-in-liquor-scam-case/articleshowprint/132243143.cms)).

**So the position is not "avoid the contested district." It is: your uncle is inside the party mainstream and Oraon is outside it.** That is an offensive position, not a defensive one — and the plan should change accordingly.

### What changes in practice

| | v3 (defensive) | v4 (current) |
|---|---|---|
| **Lead district** | Gumla only | **Lohardaga and Gumla together**, jointly branded |
| **Why** | Avoid Oraon | Lohardaga is the namesake seat and the MP's to lead; Gumla adds scale and a JMM partner |
| **Oraon's role** | Give him a face-saver | Give him a **technical stake** in a project that answers his own argument (see §1) |
| **Tone** | Never look anti-Oraon | **Still never look anti-Oraon** — but for a different reason (see §5) |

**Gumla does not drop out.** It stays co-lead for three unchanged reasons: it is more than twice Lohardaga's size (10.25 lakh vs ~4.6 lakh), it is **68.94% ST**, and **Chamra Linda** — JMM minister for ST/SC Welfare, MLA from Bishunpur — is your brid

[Snapshot excerpt: first 2500 of 22737 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/research/02-deliverability-assessment.md`
# Deliverability Assessment — the five ideas, honestly

**Question asked:** which of these can actually be delivered end to end?
**Answer:** two properly, one partially, two not by you.

This document is deliberately harder on the ideas than the pitch brief. The brief was written to help you win a room. This one is written to stop you promising something you can't finish — which in a government relationship is a much more expensive failure than not pitching at all.

---

## 0. First, "delivered" has to mean something specific

There are three different things, and conflating them is how people end up with a PowerPoint and no product:

| | What it means | Who can do it |
|---|---|---|
| **A. Build the software** | Code exists, runs, does the thing | You / a small team |
| **B. Produce the evidence** | A validated model, a costed design, a demonstrated result on real data | You, mostly |
| **C. Put it into use** | Real users, real decisions, sustained funding, someone accountable for it | Only with a state partner |

**Only #4 and #3 reach (B) without anyone's permission. Only #3 and #5 can realistically reach (C), and #5 is barely worth reaching.** That is the honest shape of this.

---

## 1. The one technical fact that changes the flagship

I checked the language stack, because Idea 1 depends entirely on it.

- **Bhashini** — the national language platform — covers India's **22 scheduled languages**. **Kurukh, Mundari and Kharia are not among them.** They are not scheduled languages.
- **AdiBhashaa** (2025) is the first open tribal-language resource: **20,000 sentence pairs each** for Bhili, Mundari, Gondi and Santali — [paper](https://ar5iv.labs.arxiv.org/html/2512.04765). It is **text-only machine translation**. It is genuinely useful and it exists — Mundari is covered.
- I could not identify **any speech corpus** for Kurukh or Kharia.

**So the pitched product — "a villager calls and speaks Kurukh, the AI understands" — requires building an ASR system for a language with no ASR training data.** That is 6–12 months of fieldwork (recording, transcription, validation with native speakers) before a single user can talk to it. It is not a 90-day pilot. AdiBhashaa's own authors note that even *text* translation into these languages underperforms translation out of them, and that fine-tuning beats few-shot LLMs — meaning you cannot shortcut this with a general model.

**This does not kill the idea. It kills the version of it in the brief.**

**What is actuall

[Snapshot excerpt: first 2500 of 12351 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/research/03-buildable-without-permission.md`
# Buildable-Without-Permission: Ideas That Need Nobody's Yes

**Question:** beyond the mining monitor, what else can be taken from zero to a working public product with little or no external dependency — and that a leader or funder will find compelling?

---

## 1. Why #4 worked (the actual recipe)

The mining monitor wasn't lucky. It had five properties. Anything that reproduces them is buildable on your own:

| Property | What it means |
|---|---|
| **1. Open data at source** | You can download it today, no MOU, no RTI, no phone call |
| **2. No usage permission** | The licence permits publication (Copernicus, VIIRS, MGNREGA, Census are all open) |
| **3. Verification at a distance** | You can check a claim without being physically there or being told the answer |
| **4. Publishable output** | The result can stand in public without anyone's seal of approval |
| **5. An audience that already exists** | Journalists, courts, auditors, activists, researchers, and officials who need evidence |

The critical fifth property is what most "civic tech" ideas miss. If nobody wants the answer, you've built a hobby.

**And the reframe that makes these politically welcome rather than hostile:** build things that give a leader *evidence they cannot otherwise get*. An MP who can say "I have independently verified that 40 of 61 roads claimed complete in Gumla are not built" is not attacking the government — he is doing oversight, which is his literal constitutional function, and he is doing it with receipts. That is welcome. What is unwelcome is an accusation without evidence.

---

## 2. The four families, and why they matter here

### Family A — Satellite truth (the #4 family)

**Data:** Sentinel-2 (10 m, 5-day), **Sentinel-1 SAR** (sees through monsoon cloud — critical in Jharkhand), Landsat (40+ year archive), **VIIRS nightlights** (monthly, 500 m), MODIS thermal/fire, GEDI forest structure. All free, all open, all downloadable without permission.

**Why it is the strongest family:** satellite data is the only evidence source that is *simultaneously* independent of the state, current, georeferenced, and impossible to dispute on provenance.

**The killer capability in Jharkhand specifically:** Sentinel-1 SAR works through the monsoon. Optical imagery is useless for four months a year here; radar is not. Almost nobody building civic tools in eastern India uses SAR. That is a real technical edge.

### Family B — The state's own published numbers, cross-examined

**Data:

[Snapshot excerpt: first 2500 of 13249 chars. The rest is only readable when the local repo is available.]
