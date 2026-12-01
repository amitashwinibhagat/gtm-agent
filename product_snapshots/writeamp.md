# Product Snapshot: WriteAmp (`writeamp`)

- **Stage:** launched
- **URL:** https://writeamp.site
- **Tagline:** System-wide on-device macOS Tab-to-complete writing assistant ($29 once, 30-day free trial).
- **Detected Stack:** Swift
- **Source Git SHA:** `1da9eb9ebeca7be7e95eb63aaf3165e16929ee84`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Lifetime up to 3 Macs, runs entirely locally. Honest catch: per-app macOS UX edge cases require ongoing maintenance.

## Documentation Files
- `CONTENT_50_IDEAS.md`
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

[Snapshot excerpt: first 2500 of 17605 chars. The rest is only readable when the local repo is available.]
