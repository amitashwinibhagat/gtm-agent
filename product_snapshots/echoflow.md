# Product Snapshot: Echo Flow (`echoflow`)

- **Stage:** launched
- **URL:** https://echoflow.one
- **Tagline:** Context-aware, on-device macOS voice dictation that matches the tone of the app you are in ($69.99 early-bird / $139.99 once).
- **Detected Stack:** unknown
- **Source Git SHA:** `76368c28170591ed7bc17247f593e3a2028701c4`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Companion marketing website lives at ~/Projects/echoflow-website. Local Whisper + on-device cleanup; free rewrite palette stays usable after trial.

## Documentation Files
- `DESIGN.md`
- `README.md`
- `Roadmap.md`
- `implementation_plan.md`
- `Docs/ASR-Evaluation-Phonon-2.5.md`
- `Docs/ASR-Evaluation-parakeet-redux.md`
- `Docs/Bonsai-Fine-Tuning-Experiment.md`
- `Docs/Bonsai-Next-Pilot-Protocol.md`
- `Docs/Model-Candidate-Scan-2026-10-09.md`
- `Docs/Model-Evaluation-Bonsai-Adapter-2026-10-09.md`
- `Docs/Model-Evaluation-Corpus.md`
- `Docs/Model-Evaluation-Five-Candidates-2026-10-09.md`
- `Docs/Model-Evaluation-LFM2.5-350M-Cleanup-2026-10-09.md`
- `Docs/Model-Evaluation-Task-Scoped-Bonsai-2026-10-09.md`
- `Docs/Model-Evaluation-Warm-Latency-Sampler-2026-10-09.md`
- `Docs/Release-Candidate-Notes-Post-1.7.11.md`
- `Docs/Transcription-Performance-Review.md`
- `Docs/User-Experience-Implementation-Log.md`
- `Docs/User-Experience-Improvement-Plan.md`
- `Docs/Versioning-Policy.md`
- `Docs/Marketing/Brand-Voice-and-Tone-Guide.md`
- `Docs/Marketing/Chat-and-DM-Share-Kit.md`
- `Docs/Marketing/Competitive-Landscape-and-Battle-Cards.md`
- `Docs/Marketing/Creator-and-Reviewer-Outreach-Playbook.md`
- `Docs/Marketing/GTM-Plan-Cosmic-Pixel.md`
- `Docs/Marketing/ICP-and-Buyer-Personas.md`
- `Docs/Marketing/KPIs-Attribution-and-Funnel.md`
- `Docs/Marketing/Paid-Ads-Quick-Start.md`
- `Docs/Marketing/Positioning-Messaging-Hierarchy.md`
- `Docs/Marketing/Pricing-Reference.md`
- `Docs/Marketing/Product-Hunt-Launch-Playbook.md`
- `Docs/Marketing/Product-Truth-Snapshot.md`
- `Docs/Marketing/Promotional-Message-Variants.md`
- `Docs/Marketing/README.md`
- `Docs/Marketing/Reddit-Launch-Strategy.md`
- `Docs/Marketing/Referral-and-Word-of-Mouth-Program.md`
- `Docs/Marketing/Show-HN-Playbook.md`
- `Docs/Marketing/Trial-to-Paid-Nurture-Sequence.md`
- `Docs/Marketing/X-and-LinkedIn-Content-Plan.md`
- `Docs/Marketing/index.html`
- `Docs/Marketing/outreach-tracker.md`
- `Docs/Marketing/render_marketing_docs.py`
- `Docs/Marketing/Gumroad/Echo Flow Download Instructions.txt`
- `Docs/Marketing/Gumroad/gumroad-product-listing.md`
- `Docs/Marketing/Gumroad/netlify-env.example`
- `Docs/Marketing/assets/social-promo-pack/app-icon.png`
- `Docs/Marketing/assets/social-promo-pack/e1-hold-talk-1080.png`
- `Docs/Marketing/assets/social-promo-pack/e1-hold-talk.html`
- `Docs/Marketing/assets/social-promo-pack/e2-rough-to-clean-1080.png`
- `Docs/Marketing/assets/social-promo-pack/e2-rough-to-clean.html`

## Recent Commits
- `76368c2 docs(marketing): re-verify the binder against 1.8.0/183 (model size ~229 MB, per-app override scope, retired action names in the GTM plan)`
- `a5a4ca5 docs: remove stray ASR evaluation doc that was committed by accident`
- `ddcc148 docs: refresh AGENTS.md for the 1.8.0 release (verification numbers, artefact hash, live-acceptance gap, roadmap and key files)`
- `a2495e1 docs: record 1.8.0 (183) release in the ledger and AGENTS.md; 2026-11-26 test-isolation incident`
- `0fde5f3 version: build 183 (1.8.0)`
- `3689af9 version: bump MARKETING_VERSION to 1.8.0 (minor)`
- `2ac2dbc feat(dictate): heads-up card in the last 3 days of the free trial (buy / enter key)`
- `f44b790 feat(onboarding): let users skip the Echo Flow AI download (built-in polishing fallback) instead of blocking setup`
- `72fa91f fix(permissions): Grant button for previously-denied Microphone/Speech now opens the Privacy pane (was a silent dead end in onboarding and the Dictate screen)`
- `36f13a1 fix(transcription): regional English language choices (en-GB/IN/AU/CA) were mapped to en-US`

## README Excerpt
# Echo Flow — Context-Aware Voice Dictation

**A private, on-device macOS dictation app that understands where you are and what you're doing.**

> **Marketing website lives in a separate repo:** [github.com/amitashwinibhagat/echoflow-website](https://github.com/amitashwinibhagat/echoflow-website). Deployed to [https://echoflow.one](https://echoflow.one). Do not edit or recreate a `Website/` folder in this repo — it is stale and will not be deployed.

Echo Flow transcribes your speech locally with the bundled Whisper `base.en` engine (Apple SFSpeech is the fallback), then polishes the output with Apple Intelligence on macOS 26+ or the bundled LFM2.5-350M cleanup model — all on-device, no account or cloud STT. But unlike every other dictation app, it **reads the room**: open Mail and it writes emails. Open Slack and it chats casually. Open Xcode and it stays verbatim. Hold a shortcut, speak, release, and context-aware text appears exactly where your cursor is.

## Why Echo Flow

| Pillar | Detail |
|---|---|
| **Context-Aware** | Detects the app you're in and adapts tone automatically — Mail→Email, Slack→Casual, Code→Verbatim |
| **Private** | Your voice and text never leave your device |
| **Offline** | Runs fully on-device after setup; model download, updates and license checks use the network |
| **On-Device AI** | Apple Intelligence on macOS 26+, or the bundled 229 MB Echo Flow AI cleanup model; rule-based fallback always available |
| **Cursor-Native** | Text lands exactly where your cursor is — no window switching |
| **Native macOS** | SF Pro typography, frosted glass sidebar, system accent color |

## Features

### Context-Aware Dictation
- **Smart Context** — Auto-detects the frontmost app and selects the perfect tone (Mail→Email, Slack→Casual, Notes→Structured, Code→Verbatim)
- **Per-app tone memory** — Override once, Echo Flow remembers your preference per app
- **Context indicator** — Recording overlay shows active tone and app name in real time
- **Hold-to-dictate** via global shortcut (⌥ + Space)
- **Streaming transcription** with on-device speech recognition
- **Auto-paste** into your active application at cursor position
- **Recording overlay** with waveform visualization and live context
- **Menu bar** quick-access with status indicator

### AI Text Polishing
- **Apple Intelligence** (macOS 26+) — tone-aware rewriting, filler removal, natural flow
- **Echo Flow AI / Fast Polish** — bundled LFM2.5-350M cleanup model, downloaded once from Hugging Face (229 MB) and verified by SHA-256
- **Rule-based fallback** — offline punctuation, capitalization, and grammar cleanup
- **Refinement tones** — Professional, Casual, Email
- **Conciseness control** — Brief, Standard, Elaborate
- **Jargon handling** — Preserve, Simplify, Explain
- **Auto-correct hesitations** — Remove ums, ahs, and repetitions
- **Punctuation mode** — Auto / None toggle
- **First-time prompt** — Alerts users to enable Apple Intelligence if disabled

### Preview & Rewrite
- **Preview Before Paste** — Review polished text in a frosted-glass popup before it lands. Edit, discard, or confirm with one keystroke
- **Quick Rewrite Actions** — Transform last dictation without re-recording: Fix Writing, Make It Shorter, Make It Longer, Sound Professional, Sound Friendly, Sound Confident, Bullet Points, Key Takeaways, Keep Original (⌥⇧Space)
- **Undo last paste** — Restore clipboard to previous content instantly

### Intelligence Rules
- **Protected words** — Never modify specific terms
- **Custom keywords** — Define your own replacements
- **Auto-capitalize** — First letter of every sentence

### History & Archive
- **SQLite-backed transcription history**
- **Word count** on each entry
- **Duration and timestamp** per transcription
- **Edit** individual transcriptions
- **AI polish badge** indicator

### UX & Delight
- **Audio feedback** — Subtle start/stop chimes confirm the system heard you
- **Tab persistence** in Settings
- **Tooltips** on every settings row

## Doc: `Docs/Marketing/Pricing-Reference.md`
# Pricing Reference

Owner: Amit · Status: verified · Last reviewed: 2026-11-26 · Verified against: v1.8.0 build 183

## Why this exists

The canonical pricing block for Echo Flow. Every other doc in this binder refers here instead of restating the numbers — that's what keeps the trial length, the earlybird price, and the regular price from drifting. If you want to mention price in a new doc, link here.

If a fact here and a fact in any other marketing doc disagree, **this file wins**. The block itself is mirrored verbatim from [Product Truth Snapshot](Product-Truth-Snapshot.md), which owns the underlying product facts.

## Canonical pricing block (verbatim — from Product Truth Snapshot)

> 14-day dictation trial starting on first launch; no credit card required. After the trial, dictation requires a lifetime license; the nine rewrite actions remain available free. Launch price is USD $69.99 (before applicable taxes) for the first 500 verified paid licenses, then $139.99. One license activates up to three Macs you personally use and includes all Echo Flow 1.x updates. 30-day refund policy via Gumroad, the merchant of record.

Rules for using this block:

- "First 500 verified paid licenses" = completed, non-refunded Gumroad purchases, excluding test/reviewer/free orders. Count source: Gumroad dashboard, verified by Amit. Enforced via a capped Gumroad offer code (500 paid redemptions).
- Existing buyers keep the broadest promise shown to them at purchase. New copy uses the "all Echo Flow 1.x updates" scope above.
- Say "paid licenses", never "users" or "seats".

## The one approved price-bearing line (allowlisted channels only)

When a channel is on the allowlist below, the line under it is the **only** phrasing allowed. Do not invent alternatives:

> Free to try for 14 days — $69.99 one-time earlybird, lifetime use, no subscription.

Channel allowlist — this line, and any price-bearing copy at all, may appear **only** in:

- ✅ LinkedIn posts.
- ✅ Essays / Substack / newsletter posts.
- ✅ The [Product Hunt](Product-Hunt-Launch-Playbook.md) description block.

Usage rules:

- ❌ Never paraphrase. Never split across two sentences. Never combine with another price-bearing line.
- ❌ Never on X, Reddit, Hacker News, WhatsApp, iMessage, Telegram, or Slack — say "free to try" and let the website carry the detail (per [Brand Voice & Tone Guide](Brand-Voice-and-Tone-Guide.md) rule 5).

## Post-earlybird update

When the first 500 verified paid licenses are sold (the 

[Snapshot excerpt: first 2500 of 5809 chars. The rest is only readable when the local repo is available.]

## Doc: `Docs/Marketing/Brand-Voice-and-Tone-Guide.md`
# Brand Voice & Tone Guide

Owner: Amit · Status: verified · Last reviewed: 2026-11-26 · Verified against: v1.8.0 build 183

## Why this exists

The single source of truth for *how Echo Flow sounds* in public. Every piece of marketing copy — channel posts, ads, sales emails, website copy, even support replies — should follow the rules here. Specific *outputs* (ready-to-send messages) live in [`Promotional-Message-Variants.md`](Promotional-Message-Variants.md) and [`Chat-and-DM-Share-Kit.md`](Chat-and-DM-Share-Kit.md); this doc owns the **principles** they derive from.

When in doubt, this guide wins. When a channel genuinely needs a different register (e.g. a legal disclaimer, a pricing footnote), match the register for the lowest common denominator of the audience and keep the rest of the document on-voice.

## Principles & rules

These are non-negotiables. Anyone publishing Echo Flow copy must follow them. If a rule conflicts with a sales goal, the rule wins — sales goals are re-thought, not the voice.

### 1. Own the build, stay humble

- **Say "I built" / "I made".** It builds trust and signals the operator is reachable.
- **Don't claim reinvention.** Phrases like "reinvent how the world writes", "the future of typing", "AI-powered everything" are off-limits.
- **Share the weird detail.** If there's a fiddly implementation choice that matters to the user ("a transient overlay shows while you record, then text pastes into the focused field"), name it. Specificity sells.

### 2. Lead with the feeling, not the spec

- "Text just lands where my cursor is" **beats** "on-device streaming transcription via WhisperKit."
- Specs belong on the website and in the help center. Marketing copy should evoke the moment after you release the hotkey.
- Test every paragraph: if you removed the product name and the spec words, would the paragraph still make sense? If yes, it's too generic — rewrite.

### 3. Voice & dictation, not autocomplete

- Echo Flow is **dictation + rewrite**, not autocomplete / Tab-completion / ghost text.
- Frame every interaction around **speaking** and **the text lands** — never "AI suggests the next words" language.
- Never use: Tab to accept, ghost text, inline suggestions, smart compose, predictive typing.

### 4. Privacy is the baseline and proof

- On-device processing is the baseline architecture, and it's our strongest verifiable proof — but it is not the universal headline.
- **Lead with privacy only for privacy-intent audiences** (priva

[Snapshot excerpt: first 2500 of 9734 chars. The rest is only readable when the local repo is available.]

## Doc: `Docs/Marketing/Chat-and-DM-Share-Kit.md`
# Chat & DM Share Kit — Echo Flow

Owner: Amit · Status: verified · Last reviewed: 2026-07-29

A short channel-deployment guide for chat and DM shares — WhatsApp, Telegram, Slack, LinkedIn, and competitor-reply situations. The tone is "telling a friend about a tool I built", not "announcing a launch".

**This kit contains no templates.** The canonical copy lives in [Promotional Message Variants](Promotional-Message-Variants.md); this guide tells you which snippet ID to deploy where. If a snippet here and the bank ever disagree, the bank wins — and fix this guide, don't fork the copy.

## Which snippet where

| Situation | Use snippet |
|---|---|
| WhatsApp founder / maker group (privacy angle) | WA-1 |
| WhatsApp friends / general group (handy angle) | WA-2 |
| WhatsApp super-short | WA-6 |
| WhatsApp longer / storytelling | WA-4 or WA-5 (WA-5 is data-dependent — fill [actual duration]) |
| Telegram productivity / Mac tool channel | TG-1 |
| Telegram founder / indie channel | TG-2 |
| Slack team channel ("we built this") | SL-1 |
| Slack public / marketing channel | SL-2 |
| Slack question-opener | SL-3 |
| LinkedIn public launch post | LI-1 (carries the one approved price line, verbatim) |
| LinkedIn privacy-led post | LI-2 |
| LinkedIn short update | LI-3 (approved price line, verbatim) |
| Someone names Wispr Flow first — WhatsApp/DM | CW-1 (short) or CW-2 (privacy-led) |
| Someone names Wispr Flow first — Telegram / public channel | CW-3 |
| Someone names Wispr Flow first — Slack | CW-4 |
| Someone names Wispr Flow first — LinkedIn comment | CW-5 |
| Someone names Wispr Flow first — conversational DM | CW-6 (permission-first, no link) |

## Deployment rules

- **CTA by intent:**
  - Discovery / demo posts → homepage: https://echoflow.one
  - High-intent asks ("where do I get it") → https://echoflow.one/download.html
  - Conversational DMs → ask permission first with NO link ("want the link?"), **or** send the link directly — never both in the same message. CW-6 is the permission-first pattern; CW-1 is the send-directly pattern.
- **Price:** never paste a price into WhatsApp / Telegram / Slack / X / Reddit / HN — say "free to try" and let the site carry the detail. The only exception is LinkedIn public posts, which use the approved line verbatim from [Pricing Reference](Pricing-Reference.md).
- **Disclosure:** in any community where you're not obviously the developer, say you built it. Undisclosed affiliation burns accounts.
- **Competitors:** CW-* snip

[Snapshot excerpt: first 2500 of 4058 chars. The rest is only readable when the local repo is available.]

## Doc: `Docs/Marketing/Competitive-Landscape-and-Battle-Cards.md`
# Competitive Landscape & Battle Cards

Owner: Amit · Status: verified · Last reviewed: 2026-11-26 · Verified against: v1.8.0 build 183 (product facts) · Competitor facts: Wispr Flow re-checked 2026-08-23; all others last checked 2026-07-29

## Why this exists

So anyone in an Echo Flow ad / post / support thread / Reddit reply knows the answer to "why not <X>?" without going off-script. Battle cards are short, claim-first, and evidence-backed. They get updated whenever a competitor ships a meaningful change.

**Rule:** never put a competitor in our marketing headline, email subject, or paid ad. They amplify us. Battle cards are for *reactive* moments — when the user asks, when a reviewer compares, when Reddit explicitly invites comparison.

**Source of truth for Echo Flow claims:** [Product Truth Snapshot](Product-Truth-Snapshot.md). Every Echo Flow statement in this doc uses its approved blocks only. If a claim here conflicts with the snapshot, the snapshot wins — fix this doc.

## How to use this doc

| Situation | Action |
|---|---|
| Writing a comparison page | Use the section format: their claims → our counter → proof → link |
| Handling "why not <X>?" in a comment | Pick the strongest 2 counters; cite the proof line |
| Writing / updating the website comparison page (`/echoflow-vs-...`) | Follow the per-competitor templates; do not invent new positions |
| Reviewing a competitor's launch | Update that competitor's card; flag any claim we need to respond to |

## Market map (2026-07-29)

| Segment | Players | What defines it |
|---|---|---|
| Cloud-first system-wide dictation | Wispr Flow, Aqua Voice | Dictate into any app; transcription and/or polish run on vendor servers; account + subscription typical; cross-platform reach |
| Local-first system-wide dictation | Superwhisper, VoiceInk, **Echo Flow** | Dictate into any app with on-device transcription; privacy is the headline; one-time purchase or free tier common |
| File & meeting transcription | MacWhisper (spans local dictation too), Otter, Granola, Fireflies | Long-form audio files, meetings, multilingual transcripts; batch-oriented, not paste-at-cursor-first |
| Built-in OS tools | Apple Dictation | Free, zero-install, ships with macOS; transcription only, no post-transcription polish layer |

**VoiceInk** — verified 2026-08-23 via [github.com/beingpax/VoiceInk](https://github.com/beingpax/VoiceInk) (repo active, pushed 2026-08-22, ~6.0k stars) and [tryvoiceink.com](https://tryvoiceink.com): 

[Snapshot excerpt: first 2500 of 19681 chars. The rest is only readable when the local repo is available.]
