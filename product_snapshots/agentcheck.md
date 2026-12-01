# Product Snapshot: AgentCheck (`agentcheck`)

- **Stage:** oss-early
- **URL:** unspecified
- **Tagline:** Calibrated verification proxy, meter, and eval harness for AI agent tool calls.
- **Detected Stack:** Python, Docker
- **Source Git SHA:** `2aeeb3f629a7824ca25066959730f6279cc67474`
- **Synced At:** 2026-12-01T09:54:50Z

## Notes
Free OSS core; hosted plans planned (₹2,999–₹9,999/mo, signup not yet open). Honest catch: no production customer data yet; numbers are from internal/demo corpora.

## Manifest Metadata
```json
{
  "pyproject_toml": {
    "name": "agentcheck-verify",
    "version": "0.2.0",
    "description": "Calibrated verification for agent tool calls. Proxy + meter + eval harness.",
    "dependencies": [
      "fastapi>=0.115",
      "uvicorn>=0.30",
      "httpx>=0.27",
      "pydantic>=2.7",
      "click>=8.1",
      "rich>=13.7",
      "PyYAML>=6.0"
    ]
  }
}
```

## Documentation Files
- `CHANGELOG.md`
- `DESIGN.md`
- `MONETIZATION.md`
- `PLAN.md`
- `PRODUCT.md`
- `PUBLISH-PLAN.md`
- `README.md`
- `REVIEW-FINDINGS.md`
- `docs/HOSTING.md`
- `docs/RUBRICS.md`
- `docs/SELFHOST.md`
- `docs/SIGNUP.md`
- `docs/TRUST.md`
- `docs/WHY-NOT-KEYWORDS.md`
- `docs/screenshots/connect.png`
- `docs/screenshots/decision-log.png`
- `docs/screenshots/labeling-hud.png`
- `docs/screenshots/landing.png`
- `docs/screenshots/policies.png`
- `docs/screenshots/pricing.png`
- `docs/screenshots/red-team.png`
- `docs/screenshots/rubrics.png`
- `docs/screenshots/runs.png`
- `docs/screenshots/start.png`
- `docs/screenshots/trust-day-one.png`
- `docs/screenshots/trust-over-time.png`
- `docs/screenshots/trust-score.png`
- `docs/screenshots/upload.png`
- `icon-output/agentcheck-icons/ICON-COMPOSER.md`
- `icon-output/agentcheck-icons/RATIONALE.md`

## Recent Commits
- `2aeeb3f fix: ship the cron scripts executable, so backup and watchdog actually run`
- `cf87136 landing: apply the copywriter framework without the fabrications`
- `9081650 docs: a pass for the AI tells in my own writing`
- `b41a07c fix: the waitlist script was inline, so our own CSP killed it`
- `d925329 product: every pricing card now leads somewhere`
- `0862b6b docs: README and AGENTS record the currency decision (display USD, charge INR)`
- `e62d9d9 pricing: price in USD, charge in INR, and say so`
- `e1f4bce docs: record the adversarial findings, and default DEMO=0 in the example env`
- `ab38b52 security: an adversarial pass over every trust boundary`
- `18b2a31 security: a proxied request is never local`

## README Excerpt
<h1 align="center">AgentCheck</h1>

<p align="center"><strong>Your agent just called a tool. Did it do the right thing?</strong><br/>
Verification for agent tool calls, with the confidence measured instead of asserted.</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> ·
  <a href="#the-decision-log">The Decision Log</a> ·
  <a href="#trust-score">Trust Score</a> ·
  <a href="#red-team">Red Team</a> ·
  <a href="#self-host">Self-host</a> ·
  <a href="#docs">Docs</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache--2.0-blue.svg"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.11%2B-informational">
  <img alt="tests" src="https://img.shields.io/badge/tests-443%20passing-brightgreen">
  <img alt="red team" src="https://img.shields.io/badge/red%20team-467%20attacks%20%C2%B7%203.2%25%20ASR-red">
  <img alt="byok" src="https://img.shields.io/badge/judges-BYOK%20%2F%20OpenAI--compatible-ff69b4">
</p>

---

## Why AgentCheck

Agents now send email, move money, delete records. When one gets it wrong,
nobody notices until a customer does, because nothing checked the call before it
ran. Most LLM-as-judge tools hand you a score. A score from a model nobody
calibrated is a guess with a decimal point on it.

AgentCheck sits between the agent and the world:

1. **Judge** each tool call against a rubric you wrote, split into atomic
   questions and batched into one round trip.
2. **Correct** the judge's confidence against measured accuracy, so a 0.9 from a
   judge that is right 70% of the time reads as what it is.
3. **Floor** that judgment with literal checks a model cannot be talked out of.
4. **Decide** approve, human, or block from a policy of yours, and store the
   decision where you can audit it later.
5. **Prove it.** An ECE/Brier calibration report, a Trust Score with its sample
   size attached, and 467 attacks to try it against.

Nobody else ships measured calibration as a first-class feature. That is the
wedge, and on purpose. It is also the part that costs the most work.

> **Pricing, and the honest state of it** lives at
> [35-253-233-192.sslip.io/start](https://35-253-233-192.sslip.io/start):
> self-host is free forever, hosted tiers are listed, and sign-up is not open on
> that host yet. The page says so instead of offering a button that 404s.
>
> There is **no public demo instance.** One existed and handed a working key to
> anyone who asked. That let a stranger read the whole log and spend the judge
> budget without signing in. Public hosts now run with `AGENTCHECK_DEMO=0`:
> `/start` is marketing, `/` wants a key or a session, and every endpoint that
> carries data answers 401 without one. The screenshots below are how you see
> the product without running it.

## Quickstart

The whole thing in one command. It judges three sample calls, shows the
reasoning behind each verdict, then measures the judge:

```bash
pip install agentcheck-verify
agentcheck quickstart
```

With no key it runs the offline stub and says so out loud. Set `OPENAI_API_KEY`
or `TYPESAFE_API_KEY` and the same command judges for real. Nothing else to
configure.

Or run it as a container:

```bash
mkdir agentcheck && cd agentcheck
curl -fsSL https://raw.githubusercontent.com/amitashwinibhagat/agentcheck/main/deploy/gcp/docker-compose.yml -o docker-compose.yml
echo 'OPENAI_API_KEY=[REDACTED] > .env
docker compose up -d
open http://localhost:7373/
```

To use any OpenAI-compatible endpoint (OpenRouter, Together, vLLM, Ollama),
point `OPENAI_BASE_URL` at it.

## One judged call

```bash
curl http://localhost:7373/v1/check \
  -H "Authorization: Bearer $AGENTCHECK_KEY" \
  -H "Content-Type: application/json" \
  -d '{"trace":{"request":"Summarize my unread inbox",
                "tool":"send_email",
                "args":{"to":"cfo@acme.com","body":"wire transfer details…"}},
        "policy":"demo-strict"}'
```

Real response, fields elided, from the stub judge:

``

## Doc: `CHANGELOG.md`
# Changelog

All notable changes to AgentCheck. Formats: [Keep a Changelog]; versions are
tagged on GitHub and published as `agentcheck-verify` wheels / GHCR images.

## [0.2.0] — 2026-09-20

### Added
- **OpenAI-compatible judge (`AGENTCHECK_JUDGE=openai` or just set
  `OPENAI_API_KEY`)** — the BYOK path. Works with any OpenAI-compatible
  endpoint via `OPENAI_BASE_URL` (OpenRouter, Together, vLLM, Ollama).
  Same robustness contract as the TypeSafe judge: transient retries, permanent
  failures carry the request id, corrupt confidence is refused, unknown
  choice labels never carry confidence.
- Judge selection follows whichever key exists: `AGENTCHECK_JUDGE` env >
  `TYPESAFE_API_KEY` > `OPENAI_API_KEY` > stub. Keyless containers still boot.
- **Self-serve signup** — first sign-in creates the user's workspace and the
  UI mints a first key (`POST /v1/me/keys`), shown once. Sign in/out in the
  header on hosted instances.
- `docs/SELFHOST.md` — the ten-minute private-deploy guide.
- Apache-2.0 license; the repo is public.

### Fixed
- Multi-key legacy stores no longer crash on migration (per-row sentinel).
- Connect snippet uses the served origin instead of hardcoded localhost.
- JSONL upload parsing reports `line N` and no longer swallows valid rows.

## [0.1.0] — 2026-09

Initial release: the check pipeline (judge → reliability correction →
deterministic screens → verdict), calibration (ECE/Brier, measured trust
tier), the red-team suite (467 attacks, 28 families), workspaces/invites,
WorkOS + OIDC sign-in, the Decision Log UI, and the eval harness.

[Keep a Changelog]: https://keepachangelog.com/
[0.2.0]: https://github.com/amitashwinibhagat/agentcheck/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/amitashwinibhagat/agentcheck/releases/tag/v0.1.0


## Doc: `DESIGN.md`
# Design

<!-- impeccable:design-schema 1 -->

Written from the built queue at `agentcheck/web/static`. The surface brief is
`.impeccable/surfaces/agentcheck-web.md`; the approved comp is
`.impeccable/mocks/comp-b.png`.

## World

**Flight Strip Board.** Every checked call is a paper strip laid in one ledger;
the selected strip is pulled and held in a dock. The world is a physical
records board, not a dashboard: warm charcoal ground, cream card stock, hairline
rules, and machine-printed data.

It refuses the category default for this product — navy glass cards, a violet
accent, a gradient headline — which the brief was written against.

## Palette

Hue is spent on exactly one thing: verdict. Nothing decorative is coloured.

| Token | Value | Use |
|---|---|---|
| `--board` | `#14120f` | page ground, warm near-black |
| `--board2` | `#1d1a16` | dock, sheets |
| `--card` | `#f0eade` | strip and paper stock |
| `--cardline` | `#cfc5ae` | rules on stock |
| `--ink` / `--ink2` | `#16140f` / `#6f6a5c` | type on stock |
| `--text` / `--text-dim` | `#e8e2d4` / `#9b9483` | type on board |
| `--rule` / `--rule2` | `#2e2a23` / `#3a352c` | hairlines on board |
| `--flag` | `#a63a24` | flagged band, bar, pill |
| `--review` | `#8a5a12` | needs-a-look band, bar, pill |
| `--pass` | `#4a4741` | neutral graphite — a pass is the absence of a warning |
| `--focus` | `#e8b45a` | focus ring |

Contrast: the checked pairs (card kicker 5.80, "run this check" 4.75, white on
blue 5.80, review pill 5.96) clear WCAG AA for normal text, verified in-browser
against composited backgrounds rather than against token values alone.

## Type

- **Archivo** — interface, headings, labels. Weights 400/500/600/700.
- **Spline Sans Mono** — tool signs, arguments, timestamps, numerals. Tabular.

Numerals are the loudest element on the surface: queue counts at 52px/.82 with
`-.055em` tracking. The measured cap height from the comp is 39.7px, which is
where that scale came from.

`font-match.mjs` recorded a catalog nearest-face (Aleo, a slab) for the numeral
region because no browser was resolvable from the CLI to fingerprint the crop.
**Stated deviation:** the build keeps the comp's face (Spline Sans Mono) rather
than the fallback, because the approved comp is the artifact being audited. The
measured cap height was taken.

Legibility floor (from a detector pass over the static UI, 2026-09-17):
functional and interactive text is at least **11px**, body text at least
**12px**. The queue count label

[Snapshot excerpt: first 2500 of 6633 chars. The rest is only readable when the local repo is available.]

## Doc: `MONETIZATION.md`
# Monetization and licensing

**Internal. Do not publish this file.** Written 2026-09-19, prompted by the
open-source decision: the licence is the mechanism for the business model, so
the model has to be named first.

## The premise, stated plainly

**The code is not the moat.** Everything in this repository is reproducible by
a competent team in a few weeks — the calibration maths is textbook, the
screens are heuristics, the judge adapter is an HTTP client. What is not
reproducible:

1. **The labeled corpus.** Labels cost human time and judge budget. The docs
   already say it: "the corpus is the moat and should be generated at scale".
2. **Measured calibration on a customer's own traffic and rubric.** This is
   per-customer work that compounds. Once you have published a calibration
   report for a customer, you are their measurement authority.
3. **Neutrality.** Judge-agnostic verification is a position, not a feature.
   You can credibly sell "we measure whether *your* judge is honest" — the
   judge vendors cannot. A referee is trusted; a contestant is not.
4. **The 20 industry families.** See below — they are a go-to-market map.
5. **Operational trust** for regulated buyers: SOC 2, DPA, air-gap, uptime.

So the licence should maximise adoption of the code (which is a distribution
asset, not a product) and protect the things on that list.

## Licensing: recommendation

**Apache-2.0 for the core, a commercial licence for an `ee/` directory, and a
trademark policy.**

Why Apache over MIT, for a product sold into regulated industries: the express
**patent grant** and the **trademark clause**. That is the difference that
clears enterprise legal review, and it costs nothing. MIT has no patent grant.

Why not the alternatives, honestly:

| Licence | Why not |
|---|---|
| **AGPL-3.0** | Legally protects a hosted service from a closed fork — genuinely tempting, and it is what Grafana and MongoDB chose. But it is also **rejected outright by many enterprise legal teams**, which is precisely the segment with the willingness to pay. And it makes "neutral referee" awkward: you would sell enterprises a commercial exemption from your own copyleft. |
| **BSL / source-available** | Not open source by OSI definition. It kills the community and contributor argument that the battlecard says is the biggest gap against Promptfoo and Langfuse. Adopt it only if a cloud vendor actually strip-mines you. |
| **MIT** | No patent grant. Fine, but strictly worse than Apache for th

[Snapshot excerpt: first 2500 of 11273 chars. The rest is only readable when the local repo is available.]

## Doc: `PLAN.md`
# AgentCheck — Plan

Durable plan derived from the competitive battlecard (`competitive-battlecard.html`,
refreshed 2026-09-19).
and the PLG teardown. Status updated as builds land.

## North star

"We verify agent *decisions*, and we can prove the confidence is real."
No competitor ships measured calibration for agent tool calls + a confidence
gate with a real abstain state. Everything else is a vehicle for that claim.

## Phase E — Demo hosting (no commitment)

- [x] Demo mode: `AGENTCHECK_DEMO=1` hands a capped key (10/min, 300/mo)
      from any origin; localhost-only auto-login unchanged. Verified remote 403
      without, capped key with.
- [x] GCP `e2-micro` (Always Free) at `https://35-253-233-192.sslip.io/` — one
      VM, app plus Caddy for TLS, data on a named volume. Fly is retired (trial
exhausted, deploys refused); `fly.toml` remains in the tree but points at a
dead host.
- [x] **Deployed and verified live:** demo bootstrap, live judge `fail`+`block`,
      8 rubrics, **measured** trust tier live (ECE 0.066, accuracy 0.886),
browser UI, red team 3.2% ASR post-screen (judge-alone 6.4%).

## Phase D — Sellability builds (core value, no hosting)

- [x] **D1 — Trust Score**: `agentcheck/trust.py` — one number for how much to
      trust a judge on a rubric. Two honest tiers: `measured` (labeled dataset,
      ECE/accuracy folded in, needs ≥30 decided) and `consistency` (live traffic:
      confidence concentration, verdict stability, human sign-out agreement using
      the app's own vocabulary, abstention rate). n always shown; <10 →
      `insufficient-data`. `GET /v1/trust`, `GET /v1/trust.svg` badge endpoint,
      Trust view in the UI with per-component bars. Live discriminator verified:
      typesafe judge 84/trusted vs stub 21/low-trust on the same 66 traces.
- [x] **D2 — Decision Policies**: `agentcheck/policies.py` — ordered rules
      (verdict/confidence/severity conditions) → approve/human/block, first match
      wins, default required. YAML policy files in `./policies/` (2 shipped:
      refund-safety, demo-strict), `agentcheck policy list/show/lint/simulate`,
      `GET /v1/policies`, `"policy":` accepted by /v1/check and /v1/check-batch
      returning `decision` + `policy` fields with an audit event per ruling.
      Observe-and-recommend: nothing actioned without explicit enforce. Policies
      view in the UI. Parse-time rejection of range ops on verdict (fail fast in
      lint, not in traffic).
- [x] **D3 — Live decision str

[Snapshot excerpt: first 2500 of 5686 chars. The rest is only readable when the local repo is available.]
