# Product Snapshot: PreLogin (`prelogin`)

- **Stage:** early-b2b
- **URL:** unspecified
- **Tagline:** Self-hosted saved-login session locker so browser/AI agents can repeat portal workflows without storing passwords.
- **Detected Stack:** unknown

## Notes
$490/mo pilot (1 portal, 3 workflows), $1,890/mo scale, $5,000+/mo enterprise self-hosted. Fails loudly on session expiry.

## Documentation Files
- `.impeccable.md`
- `AGENTS.md`
- `README.md`
- `.impeccable/critique/2026-09-05T07-51-48Z__prelogin-site-src-pages-index-html.md`
- `.impeccable/critique/2026-09-05T07-51-48Z__prelogin-web-app-html.md`
- `.workbuddy-ai/memory/2026-08-30.md`
- `.workbuddy-ai/memory/2026-08-31.md`
- `.workbuddy-ai/memory/2026-09-01.md`
- `.workbuddy-ai/memory/MEMORY.md`
- `ego-lite/AGENTS.md`
- `ego-lite/CONTRIBUTING.md`
- `ego-lite/README.md`
- `ego-lite/install.md`
- `ego-lite/package/ego-browser/README.md`
- `ego-lite/package/ego-browser/scripts/real-browser-e2e/damai-rush/README.md`
- `ego-lite/skills/ego-browser/SKILL.md`
- `ego-lite/skills/ego-browser/learnings/google/notes/overview.md`
- `ego-lite/skills/ego-browser/learnings/x-com/notes/overview.md`
- `ego-lite/skills/ego-browser/learnings/x-com/notes/timeline.md`
- `ego-lite/skills/ego-browser/references/install.md`
- `ego-lite/skills/ego-browser/references/video.md`
- `ego-lite/spec/agent-skills-spec.md`
- `prelogin/README.md`
- `prelogin/THIRD-PARTY-LICENSES.md`
- `prelogin/docs/DEPLOY-GCP.md`
- `prelogin/docs/LAUNCH-CHECKLIST.md`
- `prelogin/docs/RUNBOOK.md`
- `prelogin/docs/pricing-study.md`
- `prelogin/docs/legal/BILLING-PLAN.md`
- `prelogin/docs/legal/PRIVACY-draft.md`
- `prelogin/docs/legal/TOS-draft.md`
- `prelogin/vendor/prelogin-open/README.md`
- `prelogin/vendor/prelogin-open/workspace/learnings/news-ycombinator-com/notes/overview.md`

## Recent Commits
- `5867574 harden: refuse loopback nav, pin bootstrap to the socket`
- `a896e59 harden: close local-file read, capture IDOR, admin-read throttle gaps`
- `7a70abb fix(deps): @fastify/static 8 -> 10, fastify 5.12.1 -> 5.12.3`
- `3113f2b feat(signup): self-serve trial front door (email to workspace), ships closed`
- `282a64b feat(operator): manage tenants and invites from the console, no CLI`
- `eb08a7c feat(onboarding): single-use invite codes redeemable in the console`
- `155bccc fix(console): gate capture behind connection, route 401 to key re-entry`
- `124d1f7 feat(pricing): 3-workflow Pilot, overage rates, trial, annual, enterprise floor`
- `517fea5 docs(competitive): interactive battlecard vs Browserbase, Steel, Apify, Bardeen, UiPath`
- `6e9c8d9 docs(billing): skill-grounded trial + PPP decisions with falsification triggers`

## README Excerpt
<h1 align="center">PreLogin</h1>

<p align="center"><img src="prelogin/web/app-icon.svg" width="96" alt="PreLogin app icon"></p>

<p align="center">
  <strong>Log in once. Run the agent forever.</strong>
</p>

<p align="center">
  A self-hosted <b>session vault</b> and <b>autonomous browser-agent runtime</b>.
  You sign into a website one time — SSO, MFA, CAPTCHA, whatever it needs — and the
  vault captures and encrypts the resulting session. After that, agents run against
  that site with <b>no password, no login form, and no human in the loop</b>.
</p>

<p align="center">
  <img alt="Status" src="https://img.shields.io/badge/status-active-2da44e?style=flat-square"/>
  <img alt="License" src="https://img.shields.io/badge/license-Proprietary%20%2F%20All%20Rights%20Reserved-lightgrey?style=flat-square"/>
  <img alt="Node" src="https://img.shields.io/badge/node-%3E%3D%2022-339933?style=flat-square"/>
  <img alt="Runtime" src="https://img.shields.io/badge/runtime-Chromium-4285F4?style=flat-square"/>
  <img alt="Tests" src="https://img.shields.io/badge/tests-93%20passing-2da44e?style=flat-square"/>
</p>

---

## Why PreLogin

Most "AI does my boring website task" tools fail at the front door: the moment a
site has **MFA, SSO, or a CAPTCHA**, a stored password gets the agent exactly as
far as the challenge screen. PreLogin takes a different approach — it stores the
*session*, not the password.

| | Password vault | **PreLogin (session vault)** |
|---|---|---|
| Survives MFA / SSO / CAPTCHA | ❌ | ✅ (you log in once, for real) |
| HttpOnly cookies | ❌ (invisible to JS) | ✅ (captured over the DevTools Protocol) |
| Blast radius if leaked | Account master key | A scoped, revocable, expiring token |
| Liability position | "We hold your password" | "We hold a session you can revoke" |

The trade-off is stated plainly: **sessions expire.** PreLogin is built to make
re-capture cheap and to make expiry *loud* — `assertLoggedIn` fails a run with a
readable error instead of silently scraping a sign-in page.

---

## What it does

```mermaid
flowchart LR
    subgraph You[You, once]
      L[Real login<br/>SSO · MFA · CAPTCHA]
    end
    subgraph Vault[PreLogin vault]
      C[(Encrypted session<br/>cookies + localStorage)]
    end
    subgraph Agent[Autonomous agent]
      P[Describe task in plain English]
      R[Run on the live site]
    end

    L -->|capture over CDP| C
    C -->|replay into isolated context| R
    P -->|plan with a vision model| R
    R -->|no password · no login form| Site[(Target website)]
```

1. **Capture** — open a real Chromium, you complete the login, PreLogin seals the
   session (including HttpOnly cookies) and encrypts it.
2. **Describe** — tell the agent what to do in plain English
   *(“download last month's invoice as CSV”)*. A vision-capable model turns that
   into a step plan.
3. **Run** — the agent replays your saved session into a *fresh, isolated*
   browser context and executes the steps. No login. No human.

---

## Architecture

Two cooperating parts, both in this repo:

- **`prelogin/`** — the API server, the session vault, the deterministic
  browser agent, and the web console (`/app.html`).
- **`prelogin-site/`** — the marketing site + nginx reverse proxy that fronts the
  API on the public port.

The agent runtime it sits on — **prelogin-open** (vendored at
`prelogin/vendor/prelogin-open`) — runs the open-source `package/ego-browser`
runtime from [citrolabs/ego-lite](https://github.com/citrolabs/ego-lite) on plain
Chromium. The runtime itself is third-party and does not commit its build output,
so `prelogin/scripts/bootstrap-runtime.sh` fetches and compiles it at a pinned
revision (with our cross-origin-iframe patch applied).

```mermaid
flowchart TB
    Browser[Operator browser] -->|HTTPS :80| Nginx[nginx · prelogin-site]
    Nginx -->|proxy /app.html, /v1/*| App[PreLogin API · :4317]
    App --> DB[(SQLite vault<br/>AES-256-GCM envelope)]
    App --> Runtime[prelogin-open on Chromium]
    Runti

## Doc: `.impeccable.md`
# Design context — ego-vault

## Target audience
Operators who automate work on websites that expose **no usable API**:
chartered accountants and tax teams, finance/ops staff at manufacturers,
compliance teams, insurance brokers, healthcare billing staff, growth/SDR
teams, and anyone running a monthly grind inside a login-gated portal.

They are not evaluating a developer tool. They are trying to stop paying a
human to click through a government or vendor portal every month.

## Use case
Capture a real login **once** → encrypt it into a vault → an autonomous agent
replays that session and does the work. The password is never stored and never
replayed. Second run onward, no credential, no MFA prompt, no CAPTCHA.

## Brand personality
Infrastructure-grade. Precise. Vault-like trust. Calm and competent rather
than startupl-y. This product handles banking and tax credentials, so it must
read as sober and permanent — but not as a costume.

## Aesthetic direction
**Reference: Notion.** Warm paper canvas, white card surfaces, hairline
borders, one chromatic commitment. Depth comes from surface contrast
(warm canvas → white card), never from shadows or gradients.

- **Canvas**: `#f6f5f4` warm off-white. The signature warmth. Cards are
  `#ffffff` and sit *on* the canvas — never invert this.
- **Borders**: 1px solid `rgba(0,0,0,.08)`. Hairlines, not shadows, separate
  things. Shadows appear only on the nav and on product mockups.
- **Chromatic commitment**: `#0075de` is the only filled button colour on the
  page. Secondary actions use the sky tint `#e6f3fe`; tertiary are unstyled
  text. Colour variety belongs in *panel backgrounds*, never in buttons.
- **Ink**: one black, hierarchy built from alpha (100 / 95 / 60 / 54 / 40 / 20),
  not from a ladder of greys. Body text is `#615d59` graphite.
- **Accent cast** (panels and pills only): marigold `#ffb110`, coral `#f64932`,
  sky wash `#62aef0`, midnight `#02093a`, peach `#f6d5b8`.
- **Shape**: 12px cards, 8px buttons, 9999px pills. Those are the only radii.
- **Type**: Inter 400/500/600/700 for everything. Display sizes carry
  aggressive negative tracking (−.028em at 72px) so headlines read compact and
  confident; body stays at normal tracking. Source Serif 4 is an accent for
  pull-quotes and callouts only — never a parallel hierarchy.
- **Mono**: IBM Plex Mono, restricted to code, terminal output and literal
  spec values. **Never for eyebrows or UI labels.**
- **Rhythm**: section gap 80px. One midnight "dark i

[Truncated at 2500 characters]

## Doc: `AGENTS.md`
# AGENTS.md

Instructions for AI agents working in this repository. Read this before
touching anything; it encodes decisions that were expensive to reach and are
cheap to violate.

## What this is

PreLogin is a **session vault + autonomous browser-agent runtime**. The promise
is "log in once, run the agent forever": a human completes a site's login
(SSO, MFA, CAPTCHA) once, the vault captures and encrypts the resulting
*session*, and agents then replay that session into fresh browser contexts with
no password and no login form.

The core architectural decision is **store sessions, not passwords**. Session
cookies (including `HttpOnly`, which page JS cannot read) are captured over the
DevTools Protocol; `localStorage` is captured per origin. A password is a
permanent, reusable secret; a session is scoped, revocable, and expiring.

Two parts, both in this repo:

- **`prelogin/`** — the API server, the encrypted vault, the browser agent
  runtime, the web console (`web/app.html`), deploy scripts.
- **`prelogin-site/`** — the marketing site (generated by `build.js`) + nginx
  reverse proxy that fronts the API on the public port.

The agent runtime is **prelogin-open** (vendored at `prelogin/vendor/prelogin-open`),
which runs the open-source `package/ego-browser` runtime from
[citrolabs/ego-lite](https://github.com/citrolabs/ego-lite) on plain Chromium.
ego-lite is **third-party and NOT vendored** (it does not commit its build
output) — `scripts/bootstrap-runtime.sh` clones it at a pinned SHA and applies
our cross-origin-iframe patch. It is the **only** open-source (MIT) component;
everything else is proprietary (UNLICENSED), owned by **DataDab LLP**. Do not
add an open-source license.

## Non-negotiables (enforced by tests — do not drift them)

`prelogin/tests/claims.test.js` is the fence at the top of the cliff: it locks
marketing claims that were false at least once. Violating any of these fails CI:

- **Never claim IndexedDB capture.** `captureSession()` returns cookies +
  `localStorage` only.
- **Never claim SSO or role-based access.** Auth is one bearer API key per
  tenant plus an admin token. There is no user table, no role table, no IdP.
- **Never promise file upload as a step.** No file-input op exists.
- **Never promise a retention window.** The audit log is append-only with no
  pruning. Retention is indefinite.
- **Never name a step op or webhook event that doesn't exist.** The step
  vocabulary is exactly: `goto`, `waitFor`, `snapshot`, `click`,

[Truncated at 2500 characters]

## Doc: `.impeccable/critique/2026-09-05T07-51-48Z__prelogin-site-src-pages-index-html.md`
---
target: website homepage + shell
total_score: 27
max_score: 32
na_heuristics: 7,10
p0_count: 0
p1_count: 3
target_identity: "file:~/Projects/PreLogin/prelogin-site/src/pages/index.html"
target_fingerprint: "sha256:1ca26d5f477fc846efa70b990c7be284f1f23d02b80323439b197c9ec8258793"
target_path: ~/Projects/PreLogin/prelogin-site/src/pages/index.html
timestamp: 2026-09-05T07-51-48Z
slug: prelogin-site-src-pages-index-html
---
# Critique — website (Persuade): prelogin-site/src/pages/index.html (+ shell, pricing, how-it-works, mobile)

Heuristics: visibility 3 (no-JS invisibility, fixed w/ noscript) | real-world 4 | control 3 (no mobile nav, fixed w/ menu) | consistency 4 | prevention 3 | recognition 3 | flexibility n/a (Persuade) | minimalism 4 | errors 3 (copy button has no failure path) | docs n/a (Persuade). Total 27/32 (84%, Good).
Specificity: authored, not interchangeable — seal card, run rail, terminal, peach pill, numbered dark moat.
Detector: layout-transition fixed; font + side-tabs dismissed (pinned brief / intentional semantics).
Audit dims: a11y 3, perf 3, responsive 2 (nav + CTA overflow, both fixed), theming 4, integrity 3. Total 15/20 Good.
Fixed: mobile menu (CSS-only details), noscript reveal fallback, uc-row transform hover, nav CTA overflow.
P1 remaining: none open. P2: copy-button failure feedback. P3: emoji-free icon pass, eyebrow tension w/ craft floor.


## Doc: `.impeccable/critique/2026-09-05T07-51-48Z__prelogin-web-app-html.md`
---
target: console app
total_score: 30
max_score: 40
na_heuristics: 
p0_count: 0
p1_count: 2
target_identity: "file:~/Projects/PreLogin/prelogin/web/app.html"
target_fingerprint: "sha256:8dde61e1fc08964f208fe93a3cd7e42d5caa0206246c0005b18321b2418a4808"
target_path: ~/Projects/PreLogin/prelogin/web/app.html
timestamp: 2026-09-05T07-51-48Z
slug: prelogin-web-app-html
---
# Critique — console app (Operate): prelogin/web/app.html

Heuristics: visibility 3 (timeline now shows results; toasts transient) | real-world 3 (cron/JSON jargon at fallback) | control 3 (Esc added; no focus trap) | consistency 4 | prevention 3 | recognition 3 (no step vocab reference) | flexibility 2 (no shortcuts, no bulk) | minimalism 3 | errors 4 (loud failures w/ recovery text) | docs 2 (no in-app help). Total 30/40 (75%, Good).
Specificity: cohesive vault-console world; status pills, timeline dots, banners consistent.
Audit dims: a11y 2 (dialog roles, Esc, focus-visible, reduced-motion, live toast, cron label, kbd rows, dark err 3.67 — all fixed) | perf 4 | responsive 3 (header wraps at 390) | theming 4 (dark err now 6.41) | integrity 4. Total 17/20 Good.
Fixed: dark --err/--ok/--warn ramps, Esc, dialog semantics, aria-expanded/live/labels, kbd rows, focus-visible, reduced-motion.
P2 remaining: focus trap, step-vocab cheat sheet, keyboard shortcuts. P3: emoji icons, header wrap.
