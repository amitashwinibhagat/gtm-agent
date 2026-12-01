# Product Snapshot: PreLogin (`prelogin`)

- **Stage:** early-b2b
- **URL:** unspecified
- **Tagline:** Self-hosted saved-login session locker so browser/AI agents can repeat portal workflows without storing passwords.
- **Detected Stack:** unknown
- **Source Git SHA:** `58675746236134efc0d75e0331345ab361669e9e`
- **Synced At:** 2026-12-01T09:54:50Z

## Notes
$490/mo pilot (1 portal, 3 workflows), $1,890/mo scale, $5,000+/mo enterprise self-hosted. Fails loudly on session expiry.

## Documentation Files
- `README.md`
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
- `prelogin/docs/LAUNCH-CHECKLIST.md`
- `prelogin/docs/pricing-study.md`
- `prelogin/docs/legal/BILLING-PLAN.md`
- `prelogin/docs/legal/PRIVACY-draft.md`
- `prelogin/docs/legal/TOS-draft.md`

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

## Doc: `prelogin/docs/pricing-study.md`
# PreLogin — Pricing & Value-Prop Study (2026-09-05)

Companion to `docs/legal/BILLING-PLAN.md`. Evidence: live pulls of Browserbase,
Apify, Steel.dev, UiPath pricing (Sept 2026); our own `pricing.html`,
`BILLING-PLAN.md`, and a code search confirming **no plan/quota enforcement
exists yet** (no plan field, no run caps, no overage path).

## 1. What we actually sell

Not browser hours. Not scraping. Not "AI agents." We sell **completed
workflows behind logins that otherwise eat human hours every week** — with the
login problem (SSO/MFA/CAPTCHA) already solved, which is the exact step where
every alternative dies.

The unit of value is the **authenticated outcome**: one portal chore, done
nightly, without a human. Everything about packaging should orbit that.

## 2. Who pays, and the ROI math (willingness to pay)

Buyer: ops/finance leaders doing repetitive portal work (GST/MCA filings,
invoice pulls, statement downloads, reconciliations). Their alternatives:

| Alternative | True cost |
|---|---|
| Human doing it | 2–4 hrs/week/chore. India: ~₹25–40k/mo fully loaded (~$300–450). US/EU: $3–6k/mo |
| UiPath unattended bot | Unpublished (contact sales); industry range several $k/yr **per bot, before** implementation consultants. Brittle at redesigns |
| In-house Playwright + proxies + CAPTCHA solvers | 1 eng × weeks to build, forever to maintain; login/MFA unsolved |
| Browserbase ($20–$99 + $0.10/browser-hr) / Steel ($250 + usage) / Apify ($19–$999 + compute) | Infra is ~$0.01–0.02 per 5-min run. Cheap — but **you** solve login, and anonymous scraping dies at the login wall |

Payback at Pilot $490/mo: a US/EU chore of **~2 hrs/mo**; an Indian chore of
~**one full day/mo**. A weekly 1-hour chore pays back ~4–8× in the West,
~1.5–2× in India. Conclusion: price level is defensible in the West,
**aggressive for India** — see §5.5.

The markup over infra (~12–60× our ~$0.01–0.02/run compute) is the whole
business: customers pay for the outcome + the solved login, never for compute.
**Never price browser-hours** — that is a commodity race against Browserbase's
$0.10/hr we cannot and should not win.

## 3. Packaging teardown (current: Pilot $490 / Scale $1,890 / Enterprise custom)

**Right:**
- **Sessions as the value metric.** One session = one portal login = one
  painkiller. Sessions are scarce to the customer and cheap to us — the ideal
  axis. Keep it.
- **Runs bundled generously.** 500 / 10k runs cost us single-digit dollars in
  compute. Generosity here fee

[Snapshot excerpt: first 2500 of 7637 chars. The rest is only readable when the local repo is available.]
