# Product Snapshot: Klinote (`klinote`)

- **Stage:** oss-validation
- **URL:** https://klinote.one
- **Tagline:** Free, open-source, local-only macOS clinical scribe for therapists with sentence-level transcript citations.
- **Detected Stack:** Rust
- **Source Git SHA:** `b496502d6a3672e7fc98dc157abd63b43442d65f`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Nothing uploaded; refuses to invent unsaid details. Paid custom practice templates from $600 one-off (retired earlier $99/mo validation offer). Honest catch: working app, no pilot therapist/outcome data/EHR integration yet.

## Compliance Rules
- Clinical/health data (HIPAA context): never claim HIPAA compliance, certification, or BAA availability unless documented in the repo.
- Never claim diagnostic, treatment, or clinical-outcome benefits; it is a documentation aid, not a medical device.
- No patient stories, PHI, or invented therapist testimonials.

## Documentation Files
- `DESIGN.md`
- `PRODUCT.md`
- `README.md`
- `apps/Klinote/Resources/demo-transcript.txt`
- `apps/klinote-web/README.md`
- `apps/klinote-web/public/robots.txt`
- `apps/klinote-web/public/fonts/OFL.txt`
- `apps/klinote-web/public/fonts/README.md`
- `docs/compliance/PRIVACY.md`
- `docs/design/SCREENS.md`
- `docs/design/UX-FLOW.md`
- `docs/design/UX-PLAN.md`
- `docs/design/logos/README.md`
- `docs/design/logos/klinote-wordmark.svg`
- `docs/design/logos/preview.html`
- `docs/engineering/ARCHITECTURE.md`
- `docs/engineering/ASR.md`
- `docs/engineering/LLM-BENCH.md`
- `docs/engineering/RELEASING.md`
- `docs/engineering/ADR/0001-rust-core-swift-shell.md`
- `docs/engineering/ADR/0002-local-only-privacy-posture.md`
- `docs/marketing/KLINOTE-ONE.md`
- `docs/marketing/LANDING-COPY.md`
- `docs/marketing/collateral/README.md`
- `docs/marketing/collateral/SOURCES-AND-CLAIMS.md`
- `docs/marketing/collateral/build-report.json`
- `docs/marketing/collateral/build.py`
- `docs/marketing/collateral/index.docx`
- `docs/marketing/collateral/index.html`
- `docs/marketing/collateral/index.pdf`
- `docs/marketing/collateral/klinote-battle-cards.docx`
- `docs/marketing/collateral/klinote-battle-cards.html`
- `docs/marketing/collateral/klinote-battle-cards.pdf`
- `docs/marketing/collateral/klinote-complete-pack.docx`
- `docs/marketing/collateral/klinote-complete-pack.pdf`
- `docs/marketing/collateral/klinote-fact-sheet.docx`
- `docs/marketing/collateral/klinote-fact-sheet.html`
- `docs/marketing/collateral/klinote-fact-sheet.pdf`
- `docs/marketing/collateral/klinote-objection-handling.docx`
- `docs/marketing/collateral/klinote-objection-handling.html`
- `docs/marketing/collateral/klinote-objection-handling.pdf`
- `docs/marketing/collateral/klinote-personas.docx`
- `docs/marketing/collateral/klinote-personas.html`
- `docs/marketing/collateral/klinote-personas.pdf`
- `docs/marketing/collateral/klinote-positioning.docx`
- `docs/marketing/collateral/klinote-positioning.html`
- `docs/marketing/collateral/klinote-positioning.pdf`
- `docs/marketing/collateral/klinote-sales-playbook.docx`
- `docs/marketing/collateral/klinote-sales-playbook.html`
- `docs/marketing/collateral/klinote-sales-playbook.pdf`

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

## Doc: `docs/compliance/PRIVACY.md`
# Privacy and data handling

**This document is an engineering statement of intent, not legal advice.** It
describes what the software does with data and what must be true before it is
used with real patients. Compliance with HIPAA, GDPR, the UK GDPR, the
Australian Privacy Act or any other regime is a separate assessment that has
**not** been performed.

## Data map

| Data | Where it lives | Notes |
|---|---|---|
| Audio | A temporary WAV in the app's container while the note is written; deleted after success. On a failed capture, sealed into the recovery vault for up to 24 hours. | Never uploaded. The vault's audio is AES-GCM sealed. |
| Recovery words | The recovery vault (`Recovery/*.segments`, sealed) | When recognition succeeded but drafting failed, the timed segments are kept sealed so a retry does not re-run the microphone. Removed after a successful retry, an explicit discard, or 24 hours. |
| Transcript | SQLite (`transcripts.json`) in the local app database | Contains clinical content. |
| Note | SQLite (`notes.json`) in the local app database | Contains clinical content and template structure. |
| Encounter metadata | SQLite (`encounters`), including `patient_ref` | `patient_ref` is an opaque pseudonym. |
| Audit log | SQLite (`audit_log`), append-only | Actor, action, subject, timestamp. No clinical content. |
| Logs | Local stderr / shell logs | Must never contain clinical content or identifiers. |

Nothing on this list is transmitted anywhere. The Rust engine contains no
network code (enforced in CI). The **only** inbound network in the product is the
Swift shell's first-use download of the open-source note model it calls Quire
(`quire.gguf`, from Hugging Face). Audio and notes never leave the Mac.

Speech recognition uses the system's own model through `SpeechAnalyzer`. Klinote
makes no request for it, but be precise about what that means: the **operating
system** may fetch that speech asset on the user's behalf, once, through
`AssetInventory`. So the honest claim is the narrow, checkable one — *Klinote
contains no networking code outside the note-model download, and issues no
request to obtain speech recognition* — rather than "no network, ever". The
first-use download is also the only reason the app still carries the
`com.apple.security.network.client` entitlement.

## Identifiers

`Encounter::patient_ref` **must be an opaque pseudonym** — a random code minted
per encounter. It must never be:

- a name, initials, or any part of a name
- 

[Snapshot excerpt: first 2500 of 7438 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/design/SCREENS.md`
# Screens from the jobs

Sequence: `docs/design/UX-FLOW.md`.
This file is the screen list. If a surface does not serve a named job, it
does not ship.

**Rule:** one job, one surface. The letter is not also the caseload. The
strip is not also the note. Copy is not also file-in-the-EHR.

**Still a hypothesis.** Zero interviews. A therapist who will not capture
at all kills screens 2–3, not the letter.

---

## The jobs, and the screen each one owns

| Job (when → so I can) | Screen | Primary action |
|---|---|---|
| First open: see I can check a sentence before a 2 GB wall | **S0 · Sample** | Click a sentence |
| Client just left; get this hour in, in ten minutes | **S1 · Desk** | Dictate / type / record |
| Recording *during* the session; client must see it | **S2 · Session lamp** | Stop |
| Dictating *after*, empty room, mic on me | **S3 · Dictate lamp** | Stop |
| Defend every sentence; kill an invented line; swap voices | **S4 · Letter** | Copy note |
| Get it into the record I already use | **S5 · Copied** | Dismiss / next |
| Find Tuesday’s note, not live in a register | **S6 · Earlier** | Open one letter |

**Not a screen this round**

| Job | Why not |
|---|---|
| Process note that cannot paste into the record | Adjacent, unbuilt, unasked. A second output on S4 later — not a home. |
| Settings, templates, retention | Maintenance. Not the struggling moment. |

The current app has **S1 as home, S2 as the only capture, and S4 + S6 fused into
one window.** S0, S3 and S5 are not separate screens; the fusion is why it feels
like an EHR.

---

## S0 — Sample

**Job.** First-run wall: I need to see a letter before a download.

**When.** First launch, or “show me again.”

**On the page.** One progress note. Already filled. One line: *Click a
sentence.* The words appear beside it. Copy is visible. A caption: *Sample
text — not a real session. Nothing leaves this Mac.*

**Not on the page.** Download progress. A legal essay. A list of sessions.
A record button as the first thing.

**States.** Clicked / not yet. Copy on sample is allowed (it teaches the
path). Record and the “I will tell the client” tick live behind Record, not
here.

**Kills.** Setup sheet as first paint.

---

## S1 — Desk (home)

**Job.** Core job, the first half: the client just left; I need this hour
in.

**When.** 14:52. Eight minutes. Not browsing.

**On the page.** One question: *How is this session getting in?* Three
peers, same size:

1. **Dictate the note** — you talk, empty room.
2. *

[Snapshot excerpt: first 2500 of 6954 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/design/UX-FLOW.md`
# UX flow — the hour after the session

This is the flow we should have designed. The shipped shell is still a GP
encounter browser with the nouns swapped. That is why it feels the same.

Not code. Not tokens. The sequence a therapist lives.

---

## Who walks in

It is 14:52. The client has just gone. The 15:00 is in the waiting room.
They have eight minutes. They are not browsing a caseload. They are trying
to get *this hour* into the record without staying until 19:00, and without
a recording of that room existing on a US disk.

They have already tried Upheal or Mentalyc. Something in the draft was not
said. They quit because the audio left, not because the editor was ugly.

They may refuse to record the session at all. That is not an edge case. It
is the default in a lot of rooms. If the product’s first gesture is a red
record lamp, we have already picked the wrong job.

Pain, in order:

1. I have to write this note before the next person sits.
2. I will not send this session to a vendor.
3. I will not sign a sentence the client did not say — especially risk.
4. Recording *during* the hour may be forbidden, or it changes the work.

What they do not have: an EHR census to manage, a GP SOAP, a waiting room
of 28 six-minute slots, a need to “search consults.”

---

## What is wrong with the thing on screen today

The window is three columns: a list of encounters, a clinical letter, an
evidence margin. That is an EHR. It is the right object *after* there is a
note. It is the wrong place to *start*.

Home is a caseload. The job is one session, now.

Record is the hero. For this person, record is the ethically hardest path.

Paste is a clipboard icon and a sheet that still asks for `CLINICIAN:` /
`PATIENT:` lines. After a session they do not have a transcript. They have
ten minutes of their own voice, or a paragraph they typed.

The letter is still a filed document you inspect. The job is: check it did
not invent, then copy. Inspection is the whole product, but it is parked in
a side column.

First-run still looks like medical software that needs a 2 GB download
before it will talk to you.

Renaming “consult” to “session” does not touch any of that.

---

## The flow (four moments)

### 0. First run — prove the hire in thirty seconds

They open Klinote. They see **one progress note**, already on the page.
Not a setup wall. Not a download. Not an empty caseload.

One instruction, on the note: **Click a sentence.**

They click. The words that produced it appea

[Snapshot excerpt: first 2500 of 6903 chars. The rest is only readable when the local repo is available.]

## Doc: `docs/design/UX-PLAN.md`
# UX Plan — Klinote

**Shape brief + direction contract.** Surface: the macOS app shell and its first
authoritative surface, the note review window.

Status: code-led build (no image generation in this harness → the comp round is
skipped by contract, not by drift). Ambition is carried by the direction
contract below.

- Product truth: `PRODUCT.md`
- Visual system: `DESIGN.md`
- Engine: `README.md`, `docs/engineering/ARCHITECTURE.md`

---

## 1. The direction roll

Run against the Impeccable catalog. Required on a new visual world; it exists so
that every run does not converge on the same category default.

- **Seed key:** `4a273941`
- **Assigned:** candidate **4** of my own grounded list (below)
- **Chose:** candidate 4, built as presented.

### My grounded list, ordered by resonance

Seven visual systems drawn from the audience's own world — clinical
documentation's graphic and screen traditions — each joined to a concrete
first-surface expression.

| # | Direction | Material world | First surface |
|---|---|---|---|
| 1 | **The Dictaphone** | Olive-grey transport, tactile rocker keys, tape counter, single red record lamp | The recording strip: a mechanical deck you can trust at a glance |
| 2 | **The reading room (PACS lightbox)** | Dark room, greyscale plates on black, measurement rules, cine transport | Evidence review: note and source side by side in a darkened field |
| 3 | **The observation chart** | Ruled graph paper, plotted series, early-warning colour bands, plotted-in-ink conventions | The trend/measurement blocks inside the note |
| 4 | → **The clinical letter** | Letterhead block, ruled field grid, small-caps field labels, marginal annotations, signature and countersignature rules, a filed stamp | **The note itself as a working document**, with evidence in the margin |
| 5 | **The kardex** | Dense ruled time grid, initial boxes, drug rows | The completeness and medication blocks |
| 6 | **The theatre checklist** | Pause points, read-aloud rhythm, tick columns | Consent and recording ritual |
| 7 | **The specimen label** | Small caps, technical codes, stable identifiers | The audit trail |

Candidate 4 is the honest fourth choice: the more resonant worlds (the
machine that listens, the room where evidence is read) are stronger *stories*,
but they are surfaces, not durable systems. The clinical letter is the only one
of the seven that can carry navigation, quiet and dense content, every
interaction state, and a substantially different future su

[Snapshot excerpt: first 2500 of 18882 chars. The rest is only readable when the local repo is available.]
