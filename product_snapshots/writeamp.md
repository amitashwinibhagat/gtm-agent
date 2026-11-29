# Product Snapshot: WriteAmp (`writeamp`)

- **Stage:** launched
- **URL:** https://writeamp.site
- **Tagline:** System-wide on-device macOS Tab-to-complete writing assistant ($29 once, 30-day free trial).
- **Detected Stack:** unknown

## Notes
Lifetime up to 3 Macs, runs entirely locally. Honest catch: per-app macOS UX edge cases require ongoing maintenance.

## Documentation Files
- `AGENTS.md`
- `CONTENT_50_IDEAS.md`
- `THIRD_PARTY_LICENSES.md`
- `.agents/skills/reddit-automation/SKILL.md`
- `.commandcode/taste/taste.md`
- `Benchmarks/Private/source-docs/code-comments.txt`
- `Benchmarks/Private/source-docs/documentation.txt`
- `Benchmarks/Private/source-docs/email-prose.txt`
- `Benchmarks/Private/source-docs/messaging.txt`
- `Documentation/RELEASING.md`
- `Packages/Autocorrect/Sources/Autocorrect/Resources/frequency_dictionary_en.txt`
- `Packages/CompletionBenchmark/README.md`

## Recent Commits
- `1da9eb9 Release 1.18.9 (143): publish appcast, redirects, and ship record`
- `a95e698 Bump version to 1.18.9 (143): ghost plate fix candidate (unpublished)`
- `268adaa Record wider placement testing and the unreleased ghost-plate fix`
- `190419e Release 1.18.8 (142): publish appcast, redirects, and ship record`
- `cf6994c End-to-end review pass (ADR-315): onboarding, Settings, Tab/Opt-Tab handling, Quick Pause, autocorrect, ghost placement, download/licensing/privacy hardening, test tooling`
- `71a2a19 Website: add the Quick Pause feature card`
- `0b9f659 Bound every multi-prompt llama_decode batch by n_batch; rerank failure degrades to no-op (ADR-314)`
- `8b64446 Document the 1.18.6 measurement discipline and model-evaluation gates`
- `e304784 Release 1.18.6 (140): publish appcast, redirects, and ship record`
- `1fc288f Suppress whole-candidate character runs as insertionUnsafe (ADR-313)`

## Doc: `AGENTS.md`
# WriteAmp / WriteAmpTyping — Always-On Rules

WriteAmp is the public product name for an on-device, system-wide macOS tab-autocomplete
utility (clean-room alternative to Cotypist). The repo, app target, Swift module, bundle
id `com.datadab.WriteAmpTyping`, Application Support dir, UserDefaults keys, log paths,
Sparkle feed URLs, and DMG filenames intentionally stay `WriteAmpTyping` unless a deeper
migration is planned. Core logic and module graph are transplanted from KeyType (MIT,
github.com/johnbean393/KeyType); only branding and the app name are ours. Work is
**maintenance and iteration**, not initial construction.

**Read `docs/00-overview.md` first.** `docs/01`–`03` = architecture / prompting /
token-profile format. `docs/04-roadmap.md` = Now/Next/Later + archive. `docs/06`–`08` =
quality / performance / app-compat playbooks. `docs/09-licensing.md` = licensing
playbook. `docs/10-release-playbook.md` = end-to-end notarized release recipe.
`docs/16-end-user-experience-plan.md` tracks the shipped UX changes;
`docs/14-accessibility-verification.md` is the manual checklist and
`docs/17-end-user-verification.md` records evidence and outstanding checks.
Per-release ship records + historical "Current state" snapshots live in
`docs/release-history.md`. Append-only decisions go in `docs/05-decisions.md`
(next sequential number, newest at the bottom).

**Doc-reading discipline (don't burn context).** `docs/05-decisions.md` is 2000+ lines
and `docs/release-history.md` is 1000+ lines; both grow every release. **Do not read
either wholesale** — use the Index table at the top of `05-decisions.md` to find the
relevant ADR and read that single ADR; grep `release-history.md` for the specific
version, signature, or symptom you need. The 18 SwiftPM packages — read narrowly into
the one(s) you need, or delegate broad exploration to a subagent.

## Product principles (non-negotiable)

- Narrow the problem: predict a *short* continuation at the cursor, then discard
  anything not immediately insertable.
- **Prefer suppression to a wrong suggestion** — but only for **bad completions** (model
  output / safety / quality filters), **never** for placement. A correct suggestion must
  **always** be shown in the least-overlapping spot; never hidden just because the
  capsule/overlay would cover some text (ADR-226). Do not reintroduce placement-based
  suppression.
- Base-model continuation: the prompt ends exactly at the cursor (not chat/instruct).
- On-device & private: clipboa

[Truncated at 2500 characters]

## Doc: `CONTENT_50_IDEAS.md`
# WriteAmp — 50 Planned Content Ideas (Master List)

> The planned blog content for writeamp.site, replacing the old 12-post
> backlog (see [`docs/marketing/13-seo-content-plan.md`](./docs/marketing/13-seo-content-plan.md)
> for the supersede banner). Sized for one founder, one keyboard, ~1 post/week
> on Wednesdays per the content calendar. Each idea maps to a real search
> intent and to shipped product truth only.

## How to use this list

- Pick from the recommended first 10 first (bottom section), then continue
  down the cluster tables. Skip a week freely; batch when energy is high.
- Every post becomes 1 X thread + 1 LinkedIn post after it lands (per
  `docs/marketing/06-content-calendar.md` and `13-seo-content-plan.md`
  repurposing plan).
- Never invent a feature. Every claim below is grounded in shipped behavior
  (see grounding rules). If a post idea references something that has not
  shipped by writing time, cut it or wait.

## Product truth grounding (verify against these before writing)

| Area | Shipped fact |
| --- | --- |
| Engines | mini (SmolLM2-135M, ~0.1 GB) is the default; midi (SmolLM2-360M, ~0.27 GB); max (Qwen3-0.6B-Base, ~0.4 GB). No "nano". On battery, midi/max auto-downshift to mini. |
| Apple Intelligence | Opt-in alternative, macOS 26+ only, no model download, on-device, ~10× slower than local mini (different latency profile, not "faster"). Does not use your local writing history. Stays free after the trial ends. |
| Latency | Published bench v1: p50 mini 51 ms / midi 92 ms / max 123 ms. `/benchmarks/v1/` is live, immutable, methodology public. |
| Privacy | Inference on-device. Writing history + clipboard local, encrypted at rest (SQLCipher/GRDB), key in Keychain, **on by default** for fresh installs. Screen context (Apple Vision OCR) on by default. "Paste summaries" opt-in. |
| Network use | Only: local-model downloads, Sparkle update checks, Lemon Squeezy license verification. License activation is network-required (no offline activation). |
| Learning | Per-app. Settings → Apps & Personalization shows sample count, top phrases, history-aware rate, per-app exclude, one-tap wipe. |
| Languages | English on chosen tier; other languages swap to the multilingual model: ES, FR, DE, PT-BR, JA, KO, HI. AR experimental. ZH "coming soon". No English fallback. |
| Scope | Short completions only (2–3 to 8–12 words by setting). Secure fields excluded. Canvas apps (Google Docs, Notion, Figma text) need Screen Context; capsule in web fie

[Truncated at 2500 characters]

## Doc: `THIRD_PARTY_LICENSES.md`
# Third-Party Notices

WriteAmpTyping uses the following third-party data and libraries. Each is governed by its
own license; this file is a record of attribution, not the license text itself. The full
text of each license is reproduced at the URLs below.

## Emoji shortcode data

- **Source:** [GitHub gemoji](https://github.com/github/gemoji) (shortcode list) and
  the [Unicode CLDR](https://cldr.unicode.org/) emoji-name list.
- **License:** MIT (gemoji) and Unicode License Agreement (CLDR).
- **Used by:** `Packages/EmojiAutocomplete/Sources/EmojiAutocomplete/EmojiAutocomplete.swift`
  (`EmojiDictionary.vendoredShortcodes`).
- **Notes:** The vendored dictionary is a curated subset (~200 high-frequency shortcodes)
  derived from the gemoji and CLDR data. The original shortcode list is the source of
  truth for the shortcode → emoji mapping; this file attests that the vendored subset
  does not strip the upstream copyright notice for the gemoji shortcode list itself.

```
gemoji is licensed under the MIT License:
Copyright (c) GitHub, Inc. and contributors
Permission is hereby granted, free of charge, to any person obtaining a copy of this
software and associated documentation files (the "Software"), to deal in the Software
without restriction, including without limitation the rights to use, copy, modify, merge,
publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons
to whom the Software is furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE
FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
```


## Doc: `.agents/skills/reddit-automation/SKILL.md`
---
name: reddit-automation
displayName: "👽 Reddit Automation — find high-intent threads, reply with honest help"
description: >
  Find Reddit threads where people are genuinely asking for what you offer, then
  draft short, genuinely helpful replies — disclosing your affiliation honestly
  and naming your product only when it truly answers the question. Two moves:
  discovery — scan the right subreddits for real needs (recommendation asks,
  expressed pain, competitor mentions) and rank the few threads where you can
  actually help; drafting — write from real experience, respect each community's
  self-promo rules, and keep a human in the loop to review and post. This markets
  on Reddit the honest way: contribute value, disclose who you are, never
  astroturf. Distilled from the playbook behind doany.ai's Reddit agent. Triggers
  on "find reddit opportunities", "reddit marketing", "reddit automation", "reply
  on reddit for my product", "reddit community engagement", "reddit lead gen", or
  any ask to turn Reddit threads into genuine, disclosed marketing replies.
emoji: "👽"
homepage: https://doany.ai
license: MIT
---

# 👽 Reddit Automation

*Built by the team at [doany.ai](https://doany.ai/?utm_source=skills.sh&utm_medium=skill&utm_campaign=reddit-automation).*

**Find people on Reddit who genuinely need what you make — and reply with something actually useful, honestly disclosing who you are.**

Reddit rewards real contribution and punishes spam. The way to market here is not to hide — it's to genuinely help, disclose your affiliation, and only bring up your product when it truly answers the question. This skill runs two moves: find the few threads where you can actually help, then draft a reply worth posting.

[doany.ai](https://doany.ai/?utm_source=skills.sh&utm_medium=skill&utm_campaign=reddit-automation) · [GitHub](https://github.com/doany-skills/skills)

## When to use

- "Find Reddit opportunities for my product this week"
- "Someone's asking for a tool like mine on r/… — help me reply"
- "Help me engage on Reddit for my product, honestly"
- "Turn these Reddit threads into replies I can review and post"

## First, get the product context (once)

Before either phase, pin down — from the user, or their site:

- **What they sell** and the one-line value prop
- **Who the buyer is** (ICP) and the **pains** they feel
- **Competitors** (names people would mention)
- **Target subreddits** (5–15 where the buyer actually hangs out)
- A few **high-intent sea

[Truncated at 2500 characters]
