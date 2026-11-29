# Product Snapshot: Klinote (`klinote`)

- **Stage:** oss-validation
- **URL:** https://klinote.one
- **Tagline:** Free, open-source, local-only macOS clinical scribe for therapists with sentence-level transcript citations.
- **Detected Stack:** Rust

## Notes
Nothing uploaded; refuses to invent unsaid details. Paid custom practice templates from $600 one-off (retired earlier $99/mo validation offer). Honest catch: working app, no pilot therapist/outcome data/EHR integration yet.

## Documentation Files
- `AGENTS.md`
- `DESIGN.md`
- `PRODUCT.md`
- `README.md`
- `.commandcode/taste/taste.md`
- `.commandcode/taste/taste/taste.md`
- `.impeccable/critique/2026-09-11T16-05-02Z__apps-klinote-sources-review-reviewwindow-swift.md`
- `.impeccable/critique/2026-09-15T15-35-48Z__apps-klinote-sources-review-reviewwindow-swift.md`
- `apps/Klinote/Resources/demo-transcript.txt`
- `apps/klinote-web/README.md`

## Recent Commits
- `b496502 klinote-web: require --site on deploys, record project rename`
- `3e273c9 release: 0.1.7`
- `c3dde0c web: make the enquiry reader read honeypot entries`
- `ed0d805 docs: align claims, licence and guards with the code`
- `abc84e2 web: report contact delivery honestly, and make the page usable on a phone`
- `c6ce36d product: keep capture, note fidelity and review claims truthful`
- `fad6e43 agents: map the marketing site, and correct the network contract's scope`
- `bc91f3c contact: notify from enquiries@klinote.one to amit@datadab.com`
- `0d52ccd contact: notifications live, and a sender you can change without a deploy`
- `14797d6 contact: announce submissions, and a reader for when nobody is told`

## README Excerpt
# Klinote

**The session stays in the room. The note still gets written.**

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/amitash)

Klinote is a local-only clinical scribe for macOS, free and open source. It turns a
consultation into a structured note **on the clinician's own Mac**, and links every
sentence in that note back to the words that were actually said. Nothing is uploaded.
There is no account, no per-token bill, and no data-processing agreement, because
there is no data processor.

The interesting part is not that the AI is local. It is that **a note from Klinote can be
audited** — sentence by sentence, against a transcript that never left the machine — and
that the source proving the privacy claim is sitting here, with a CI check that fails the
build if anyone quietly breaks it.

```
 recording ──► SpeechAnalyzer ──► diarisation ──► note engine ──► review ──► clinician
               (system API)       (in scribe-core)  (Quire, or     (evidence   signs.
                OS-owned,                            on-device      margin)    the
                no upload                            Apple model)              machine
                                                                              never does.
```

| | |
|---|---|
| **Platform** | macOS 15+. On-device speech and the Apple note model need macOS 26+. |
| **Stack** | Rust engine (11 crates) + SwiftUI shell, over a hand-written C ABI |
| **Privacy** | Audio and text never leave the Mac. Enforced by a script you can run yourself |
| **Tests** | 113 Rust, 88 Swift, 7 gate checks, green under `./scripts/gate.sh` |
| **Size** | 17 MB app bundle, 6.5 MB archive. The optional note model is a separate 1.9 GB download |
| **Licence** | Apache-2.0 |
| **Status** | A working app. Not a validated product. [See exactly which is which](#what-is-done-and-what-is-not) |

---

## Contents

- [See it](#see-it)
- [The problem it actually solves](#the-problem-it-actually-solves)
- [The promise, and how to check it yourself](#the-promise-and-how-to-check-it-yourself)
- [What a note is, mechanically](#what-a-note-is-mechanically)
- [One example of the standard this holds itself to](#one-example-of-the-standard-this-holds-itself-to)
- [What it is not](#what-it-is-not)
- [Architecture](#architecture)
- [Quickstart](#quickstart)
- [How quality is measured](#how-quality-is-measured)
- [What is done, and what is not](#what-is-done-and-what-is-not)
- [The privacy model](#the-privacy-model)
- [Contributing](#contributing)
- [Support](#support)
- [Documentation](#documentation)

---

## See it

These are the real app, dark appearance, on a **synthetic** session — the bundled
`apps/Klinote/Resources/demo-transcript.txt`, typed in rather than recorded. Not mock-ups,
and not a patient.

### How a session gets in

![The paste screen, headed "How is this session getting in?"](docs/screenshots/01-how-a-session-gets-in.png)

Recording is not the only door. "Paste what was said" is the concierge path — a transcript
from anywhere becomes a structured note — and it is how the app is tested. The subtitle is
the product in one line: *the next client is soon.*

### The note, and the words behind it

![Therapy Session Note with the evidence margin beside it](docs/screenshots/02-the-note-and-its-evidence.png)

Five sections, filled from what was actually said, beside the margin that can justify each
one. The margin states its own contract: **click any sentence to see the words that produced
it.** The matching phrases are emphasised in the margin rather than in the note, so the
document reads as a document and the evidence stays one click away.

Note what the status says: **Ready · 4 not filed.** Four things the client said did not
belong in any section, and the app says so instead of dropping them.

### The last mile, and what it admits

![Copied, with the unfiled statements and completeness line st

## Doc: `AGENTS.md`
# AGENTS.md — Local Clinical Scribe

Read this first. It is the durable briefing for any agent or session working in
this repo. Deep detail lives in `docs/`; this file gives the map, the
invariants, the commands, and the gotchas.

## What this is

**Klinote** — on-device ambient clinical documentation for macOS. A recording goes
in; a structured, template-matched clinical note comes out, with every sentence
traceable to what was said. Nothing leaves the Mac.

- **Public name:** Klinote. Internal crate names stay `scribe-*` (the same
  convention as WriteAmp over `WriteAmpTyping`).
- **Engine:** Rust, Cargo workspace under `crates/`. Complete and tested.
- **Shell:** Swift/SwiftUI under `apps/Klinote/`. M1 complete: menu bar, recording
  strip, review window with evidence margin, settings. Builds and launches.
- **Status:** speech recognition is the system's `SpeechAnalyzer` (Klinote ships
  no speech model; macOS may fetch its asset once), SQLCipher at rest, Quire on
  device, sandboxed and notarized. Latest release is v0.1.7. Concierge validation is still outstanding, now recast to
  therapists (`docs/product/PRODUCT-TRUTH.md`).
- **Marketing site:** `apps/klinote-web/` — the public page at
  [klinote.one](https://klinote.one). TanStack Start on Netlify, a separate
  surface with a separate deploy. It is the only code in this repository allowed
  to use the network, and it never sees patient data.

**Design first.** Before changing anything visual in the *product*, read
`PRODUCT.md`, `DESIGN.md` and `docs/design/UX-PLAN.md`. They are the source of
truth; if product code disagrees with `DESIGN.md`, the code is wrong. The
marketing site is a different surface: it follows the Pelmatech spec and
`docs/marketing/LANDING-COPY.md`, and `DESIGN.md` does not govern it.

## THE CONTRACTS (do not weaken, ever)

**1. Local-only.**
There is no networking code in the product, and there must never be one.
No analytics, no crash reporting, no telemetry, no "anonymous usage stats". If a
feature seems to need a network call, it is the wrong feature. This is the
product's entire reason to exist.

**Scope, because the old wording was too broad.** This contract governs the
product: `crates/` and `apps/Klinote/`. It does not describe the repository as a
whole, and an earlier version of this paragraph saying "no networking code in
this workspace" was false from the day `apps/klinote-web/` landed. The marketing
site does use the network, in three named places: it hot-links its i

[Truncated at 2500 characters]

## Doc: `DESIGN.md`
# DESIGN.md — Klinote

The durable visual system for Klinote. Product truth lives in `PRODUCT.md`; the
direction and its contract live in `docs/design/UX-PLAN.md`.

Written from the built world. Tokens below are the source of truth; if code and
this file disagree, this file wins and the code is wrong.

---

## The world

**The clinical letter.** A note is a formal document addressed to the record:
letterhead, ruled field grid, structure, marginal annotation, a signature block,
a filing stamp. Klinote renders the generated note as that document and puts the
evidence in the margin, where careful readers have always put it.

Two consequences that govern every decision:

1. **Brand lives in the document, not the chrome.** The letterhead rule, the
   section tabs and the marginal marks carry identity. Toolbars, controls and
   selection use the system accent, because a clinician's accessibility
   preferences outrank our brand.
2. **Nothing is decoration.** Every rule separates something; every mark refers
   to something; every colour means something and is restated in words.

## Colour

**Strategy: Restrained.** Neutrals carry the surface; one ink accent carries
identity; two reserved semantic colours are used for nothing else.

Ground, text and selection resolve from macOS semantic colours so that light
mode, dark mode, increased contrast and the user's accent preference all work
without a second palette.

| Token | Light | Dark | Use |
|---|---|---|---|
| `ground.desk` | `windowBackgroundColor` | — | Window chrome, sidebar, toolbar |
| `ground.document` | `textBackgroundColor` | — | The note plane |
| `ground.margin` | `underPageBackgroundColor` | — | Margin column |
| `ground.recessed` | `controlBackgroundColor` | — | Inputs, non-selected rows |
| `rule.hairline` | `separatorColor` | — | Module borders, field rules, graticule |
| `text.primary` | `labelColor` | — | Note body, headings |
| `text.secondary` | `secondaryLabelColor` | — | Field labels, metadata |
| `text.tertiary` | `tertiaryLabelColor` | — | Placeholders, disabled |
| `accent.control` | `controlAccentColor` | — | Selection, focus rings, standard controls |
| **`ink`** | `#16324F` | `#9CC3E5` | Letterhead rule, section tabs, document headings |
| `ink.rule` | `#16324F` @ 22% | `#9CC3E5` @ 28% | The 2 pt letterhead rule |
| **`record`** | `#C0392B` | `#FF6B5E` | The act of recording — lamp, trace, strip border. Nothing else, ever |
| **`caution`** | `#A86400` | `#FFB340` | Something a clinician

[Truncated at 2500 characters]

## Doc: `PRODUCT.md`
# Product

<!-- impeccable:product-schema 1 -->

## Platform

macos

## Stack

Swift/SwiftUI shell over a Rust core (Cargo workspace in `crates/`), linked as a
static library through a hand-written C ABI. Project generated with XcodeGen.
The Rust engine contains no networking code (see `docs/engineering/ADR/0002`).
The Swift shell's only network action is a first-use download of the open-source
note model it calls Quire; audio and notes never leave the Mac. Speech
recognition uses the system's own `SpeechAnalyzer`, so listening needs no
download at all.

## Users

**Primary:** therapists, psychologists, psychiatrists in cash-pay or two-room
practices. Mac already on the desk. The note *is* the record. A session on a
US vendor’s disk is a hard no — ethics, licence, or law.

**Also:** someone who tried Heidi / Mentalyc / Upheal, got an invented finding,
and quit because of the cloud, not the editor. A room where the recording is
not allowed to leave the building (some EU, forensic, high-profile).

**Not:** GPs who are fine with Heidi Free. Dentists, vets, physios as a product
line. Anyone whose objection to a cloud scribe was the editor.

Canonical statement: the positioning block in `docs/product/PRODUCT-TRUTH.md`.

## Product Purpose

Turn a session (recorded, or dictated after) into a progress-note draft the
therapist can stand behind, entirely on their Mac. They review, correct and
sign; the machine never signs, never invents, never silently drops.

Success is a note they would have written, in less time than writing it, every
sentence cited to words that were said. If the draft puts words in the
client’s mouth, or reviewing it takes longer than typing, the product has
failed regardless of how good the transcription was.

## Positioning

> The session stays in the room. The note still gets written.

Not transcription. Not a cheaper Mentalyc. The product is:

- **the room** — audio never leaves the Mac; there is no US vendor in the session;
- **the citation** — every sentence shows the words that produced it; quotes
  that are not in the transcript do not enter the note;
- **the progress note** — DAP / BIRP / their form, not a SOAP dump;
- **the refusal to invent** — no feeling, risk, or finding the client did not name;
- **the last mile** — copy, then paste into the record they already use.

## Operating Context

An examination room. The clinician is sitting with a patient, or has just
finished with one and has three minutes before the next. The Mac is o

[Truncated at 2500 characters]

## Doc: `.commandcode/taste/taste.md`
# Taste
See [taste/taste.md](taste/taste.md)
