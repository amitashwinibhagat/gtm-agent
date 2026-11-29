# Product Snapshot: Echo Flow (`echoflow`)

- **Stage:** launched
- **URL:** https://echoflow.one
- **Tagline:** Context-aware, on-device macOS voice dictation that matches the tone of the app you are in ($69.99 early-bird / $139.99 once).
- **Detected Stack:** unknown

## Notes
Companion marketing website lives at ~/Projects/echoflow-website. Local Whisper + on-device cleanup; free rewrite palette stays usable after trial.

## Documentation Files
- `AGENTS.md`
- `CLAUDE.md`
- `DESIGN.md`
- `README.md`
- `Roadmap.md`
- `implementation_plan.md`
- `.agents/skills/reddit-automation/SKILL.md`
- `.clinerules/00-precedence.md`
- `.clinerules/01-workflow.md`
- `.clinerules/02-platform-android.md`
- `.clinerules/02-platform-ios.md`
- `.clinerules/02-platform-web.md`
- `.clinerules/README.md`
- `.clinerules/workflows/bugfix.md`
- `.clinerules/workflows/design-spec.md`
- `.clinerules/workflows/feature-delivery.md`
- `.clinerules/workflows/plan-feature.md`
- `.clinerules/workflows/release-prep.md`
- `.kilo/mode/frontend-specialist.md`
- `.kilo/plans/1778649949993-shiny-harbor.md`
- `.kilo/plans/1778864277877-nimble-panda.md`
- `.kilo/plans/1780532392000-quality-reset.md`
- `.kilo/plans/1781960175064-internal-execution-roadmap.md`
- `.kilo/plans/1783667543971-cross-platform-tauri-port.md`
- `.kilo/plans/1784224074339-trust-conversion-product-improvements.md`
- `.kilo/plans/1785217908966-rewrite-reliability-and-release-parity.md`
- `.kilo/plans/1785323486994-marketing-launch-readiness-reset.md`
- `.kilo/plans/1785408982189-marketing-project-management-system.md`
- `.kilo/plans/1785496588264-long-form-clinical-notes.md`
- `.kilo/plans/1786037698224-echo-flow-improvement-plan.md`
- `.kilo/plans/README.md`
- `.kilo/sessions/builds/README.md`
- `.kilo/skills/release-build/SKILL.md`
- `.kilo/skills/website-changes/SKILL.md`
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

## Doc: `AGENTS.md`
# Echo Flow — Project Context

## What This Is

Echo Flow is a **private, on-device macOS dictation app** with AI-powered text polishing. Users hold ⌥+Space, speak, release, and their words are transcribed and polished into the frontmost text field. No cloud STT, no account required.

**Stack:** SwiftUI, AppKit, SFSpeechRecognizer, AVFoundation, FoundationModels, llama.cpp (vendored Prism fork), StoreKit, SQLite.swift, HotKey
**Min:** macOS 15.0, Xcode 16+, Apple Silicon — **Current SDK:** macOS 27.0 (Xcode 27). Deployment target stays 15.0; `FoundationModels` is weak-linked.
**Website repo:** `echoflow-website` (deployed to https://echoflow.one via Netlify, separate repo). License API: `https://echoflow.one/api/license/*` — do not expose `LICENSE_INSTANCE_SECRET`.

---

## Build Commands

```bash
cd EchoFlow && ./Scripts/fetch_bundled_models.sh && xcodegen generate
xcodebuild -project EchoFlow.xcodeproj -scheme EchoFlow -configuration Debug build CODE_SIGNING_ALLOWED=NO
xcodebuild -project EchoFlow.xcodeproj -scheme EchoFlow -destination 'platform=macOS' test CODE_SIGNING_ALLOWED=NO -only-testing:EchoFlowUIReviewTests/<TestClassName>
./Scripts/build_dmg.sh                          # notarized DMG — required for on-device speech
./Scripts/distribute.sh check                   # certs, version pipeline, notarization credential
./Scripts/build_mas.sh --upload --api-key "[REDACTED_KEY_ID]" --api-issuer "[REDACTED_ISSUER]" --api-key-file "$HOME/private_keys/AuthKey_[REDACTED_KEY_ID].p8"
```

**CRITICAL — DMG must be notarized.** `requiresOnDeviceRecognition = true` silently fails with error 1110 on any Mac other than the dev machine without notarization. Always `./Scripts/build_dmg.sh` with no flags. Never `--skip-notarize`.

**Notarization prerequisites:** Developer ID `DataDab LLP ([REDACTED_TEAM_ID])` in Keychain, plus notarization credentials for `notarytool`. **Primary (what releases actually use):** the App Store Connect API key at `~/private_keys/AuthKey_[REDACTED_KEY_ID].p8` (key id `[REDACTED_KEY_ID]`, issuer `[REDACTED_ISSUER]`). **Fallback:** Keychain profile `AC_NOTARY_PROFILE`, which no longer exists on the release machine (verified 2026-09-10) — recreate it with `xcrun notarytool store-credentials AC_NOTARY_PROFILE …` if you prefer profile-based auth. `EchoFlow/Scripts/notarize.sh` tries the API key first and reports which credential it used. Apple ID `[REDACTED_EMAIL]`.

**Fallback restore point:** git tag `v1.0.0` (commit `2ad296

[Truncated at 2500 characters]

## Doc: `CLAUDE.md`
# CLAUDE.md

Project guidance now lives in [`AGENTS.md`](./AGENTS.md). Please read that file — it is the canonical source of build commands, architecture, design system, critical rules, and thread safety notes.

This file is kept as a stub so older Claude Code versions (and any external tooling expecting `CLAUDE.md`) continue to resolve to the same content.


## Doc: `DESIGN.md`
# Echo Flow Design System: The Fluid Native Persona

## 1. Overview & Creative North Star

The Creative North Star for Echo Flow is **"The Fluid Native Persona"** — a macOS-native design philosophy built on Apple's HIG. The interface feels like a natural extension of the OS: precise at the point of interaction, softly diffused at the periphery. Tonal depth layering replaces borders; spring animations replace linear motion.

**Theme:** Adaptive — respects system light/dark mode. Clean Apple aesthetic with purple accent in both appearances. The color palette automatically switches between light and dark variants using `NSColor` dynamic providers. In light mode: white cards, subtle shadows, vibrant purple accents. In dark mode: dark surface containers (#121214–#2c2c2e), light text (#ffffff), same vibrant purple accents.

---

## 2. Colors & Atmospheric Depth

### Primary Palette
All colors are **adaptive** — they automatically switch between light and dark variants. Hex values shown are for light mode; dark mode variants are defined in `DesignSystem.Colors` using `NSColor` dynamic providers.

| Token | Light | Dark | Usage |
|---|---|---|---|
| `primary` | `#7c5cff` | `#7c5cff` | Vibrant Purple — AI accent, interactive elements, buttons |
| `accent` | `Color.accentColor` | — | System accent color — used for sidebar selection (respects user preference) |
| `primaryContainer` | `#ede9fe` | `#2d1b4e` | Purple container for accent backgrounds |
| `tertiary` | `#a78bfa` | `#a78bfa` | Soft Purple — Apple Intelligence features, Smart Context |
| `secondary` | `#8e8e93` | `#8e8e93` | Neutral gray — secondary accents |
| `surface` | `#f5f5f7` | `#1c1c1e` | Main background |
| `surfaceContainerLowest` | `#ffffff` | `#121214` | Deepest card/container backgrounds |
| `surfaceContainerLow` | `#f9f9fb` | `#1a1a1c` | Primary containers, sidebar pages |
| `surfaceContainer` | `#f0f0f2` | `#1e1e20` | Interactive card surfaces |
| `surfaceContainerHigh` | `#e8e8ea` | `#252527` | Elevated elements, hover states |
| `surfaceContainerHighest` | `#dedee0` | `#2c2c2e` | Floating elements, disabled states |
| `onSurface` | `#1a1a1c` | `#ffffff` | Primary text |
| `onSurfaceVariant` | `#6e6e73` | `#a0a0a5` | Secondary text, metadata |
| `onPrimary` | `#ffffff` | `#ffffff` | White text on primary backgrounds |
| `outline` | `#c7c7cc` | `#545458` | Hairline separators |
| `outlineVariant` | `#d1d1d6` | `#48484a` | Ghost borders at ≤15% opacity |

### Status Colors
| Token | Hex | Usage

[Truncated at 2500 characters]

## Doc: `Roadmap.md`
# Echo Flow — Product Roadmap

## Product Thesis

**Echo Flow is not a dictation app. It is a writing accelerator that happens to use your voice.**

The strategic goal is to make Echo Flow the most reliable and trusted way to turn speech into polished work output on macOS — then expand into a system-wide intelligence layer that understands context, learns the user, and becomes indispensable for professional workflows.

### Guiding Principles

1. **Zero-config by default** — The best settings are the ones users never touch. The app should infer tone, format, and intent from context.
2. **System-native over standalone** — Integrate with Shortcuts, Calendar, and the clipboard ecosystem. Do not build app-specific integrations that fracture the experience.
3. **Capture completeness before speed** — Echo Flow must never drop the opening, middle, or ending of what the user said. Latency improvements are only acceptable when they preserve capture integrity.
4. **Trust before intelligence** — Users must trust the output before they will rely on it. Preview, undo, and correction memory are higher priority than new AI features.
5. **Privacy as product** — Every feature reinforces the "100% on-device" narrative. No cloud, no accounts, no telemetry that leaves the device.
6. **Generous free, transformative Pro** — Free tier must handle 80% of use cases. Pro must save users meaningful time in recurring workflows.

---

## Current State Summary

Echo Flow is a **private, on-device macOS dictation app** with AI-powered text polishing. The core loop — *press shortcut → speak → polish → paste* — is now reliability-first: the known-good May 21 notarized DMG prioritizes complete audio capture and recorded-file verification over streaming-only latency shortcuts.

**Minimum:** macOS 15.0, Apple Silicon  
**Distribution:** Mac App Store + Direct DMG (notarized)  
**Public direct flow:** Trial-first website download at `https://echoflow.one/download.html`; public DMG at `https://echoflow.one/echoflow.dmg`; Gumroad used only for lifetime license checkout and generated license keys.  
**Latest public DMG:** `EchoFlow/dist/EchoFlow.dmg`, notarization submission `[REDACTED_SUBMISSION_ID]`, built May 26, 2026, SHA-256 `0151bc4a82febeba80427802d065700914c3a04363a60ab71e98b1c32cc6701a`, published via `echoflow-website` commit `fb2d3bf`.  
**Known-good transcription baseline:** May 21 DMG submission `[REDACTED_SUBMISSION_ID]`. User-tested as the most reliable tran

[Truncated at 2500 characters]
