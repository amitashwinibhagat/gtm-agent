# Product Snapshot: OrderDesk (`orderdesk`)

- **Stage:** launched
- **URL:** https://orderdesk.space
- **Tagline:** WhatsApp order book and web dashboard for Indian Instagram and WhatsApp resellers (₹499/mo early, then ₹999/mo).
- **Detected Stack:** unknown
- **Source Git SHA:** `3c139da1a06cbcd2f5e8f4d0e320c228be3c61b3`
- **Synced At:** 2026-12-01T09:54:49Z

## Notes
Hindi/English WhatsApp commands (PAID 104 / भुगतान 104), Meta template payment reminders, nightly digest. AI never marks orders paid without seller confirmation.

## Documentation Files
- `DEVELOPMENT_PLAN.md`
- `OUTREACH.md`
- `PRODUCT_SCREENS.md`
- `README.md`
- `audit/00-baseline.md`
- `audit/02-data-privacy.md`
- `audit/03-reliability.md`
- `audit/04-performance.md`
- `audit/05-scalability.md`
- `audit/06-maintainability.md`
- `audit/07-testing.md`
- `audit/08-cicd-supply-chain.md`
- `audit/09-finops.md`
- `audit/10-ux-a11y.md`
- `audit/11-adoption.md`
- `audit/12-distribution.md`
- `audit/13-revenue.md`
- `audit/14-roadmap.md`
- `audit/15-p0-remediation-plan.md`
- `audit/16-p0-implementation-record.md`
- `audit/README.md`
- `audit/_coordination.md`
- `audit/evidence/experiments/e1-onboarding-and-erasure.out.txt`
- `audit/evidence/experiments/e11-login-binding.out.txt`
- `audit/evidence/experiments/e16-writeceiling.out.txt`
- `audit/evidence/experiments/e17-firstrun.out.txt`
- `audit/evidence/experiments/e18-selfforward.out.txt`
- `audit/evidence/experiments/e2-parser-fuzz.out.txt`
- `audit/evidence/experiments/e3-schema-drift.out.txt`
- `audit/evidence/experiments/e4-razorpay-webhook.out.txt`
- `audit/evidence/experiments/e5-perf.out.txt`
- `audit/evidence/experiments/e9-cancel-lockout.out.txt`
- `audit/evidence/scanners/scratch-copy-missing-tracked-files.txt`
- `audit/evidence/tests/baseline-gates-summary.txt`
- `audits/2026-08-e2e-claims/REPORT.md`
- `audits/2026-08-website/REPORT.md`
- `audits/2026-11-visual-pass/README.md`
- `bot/README.md`
- `brand/README.md`
- `brand/app-icons/dark/ICON-COMPOSER.md`
- `brand/app-icons/dark/RATIONALE.md`
- `brand/app-icons/frosted/ICON-COMPOSER.md`
- `brand/app-icons/frosted/RATIONALE.md`

## Recent Commits
- `3c139da docs(audit): 2026-11 audit reports, evidence and the P0 remediation record`
- `b3e76ed docs: referral design, revenue execution notes, sales outreach playbook`
- `3ba1437 chore(videos): keep the Hyperframes project sources, ignore renders and caches`
- `28667d7 seo(website): og and twitter tags, absolute hreflang on 16 pages`
- `3b999fc fix(deploy): poll health instead of a fixed sleep after restart`
- `10fa4fb docs(agents): record the login, webhook, erasure, routing and cancel invariants`
- `7c961e0 test(bot): money-path regression suite for the P0 fixes`
- `d651bd5 fix(routing): explicit seller intent beats the buyer path (ADOPT-01)`
- `bbe0ac6 fix(data): erase held orders and purge replayed buyer data (DATA-01)`
- `c7f93ec fix(auth): bind login codes to the seller number the browser claimed (SEC-01)`

## README Excerpt
# orderdesk

WhatsApp order desk for Indian Instagram and WhatsApp resellers.

A seller forwards a chat message to the bot and the order is captured. One-word
commands update status (`PAID 104`, `भुगतान 104`). Payment reminders go out on
approved Meta templates, a digest lands nightly, and a web dashboard shows what
is owed and what shipped.

**Live:** [orderdesk.space](https://orderdesk.space) · dashboard `app.orderdesk.space` · bot `wa.orderdesk.space`

**Pricing:** ₹499/mo pilot (first 500 sellers, locked), then ₹999/mo.
7×24h free trial, then lock until a Razorpay Autopay mandate exists. No grace day.

---

## Architecture

Single GCP e2-micro (us-central1), Caddy fronting three hosts:

```
orderdesk.space      -> website/      (static)
wa.orderdesk.space   -> bot :8080     (Fastify, Node 22, node:sqlite)
app.orderdesk.space  -> dashboard :3001 (Next.js 16 / React 19)
                        ocr :8081      (RapidOCR, localhost only)
SQLite /var/lib/orderdesk/orders.db (WAL, shared by both processes)
```

No native modules, no external database, no queue. One machine, one file to back up.

## Layout

| Path | What |
|---|---|
| `bot/` | WhatsApp Cloud API bot: Fastify webhook, rule-based parser, crons |
| `dashboard/` | Next.js seller dashboard + buyer `/pay` and `/track` pages |
| `shared/` | Code both processes import: order-status writer, i18n UX copy, IST time |
| `ocr/` | RapidOCR sidecar (`ocr/rapidocr/` is the live one) |
| `website/` | Static marketing site, English + Hindi |
| `docs/` | Audits, template notes, seller guides, `docs/reports/` for scan output |
| `scripts/` | `deploy.sh`, backup installer, Meta verification |

## Quick start

```bash
# bot
cd bot
cp .env.example .env          # fill in Meta credentials + DATABASE_PATH
npm install
npm test                      # parser + unit + UX + templates + signature + maintenance
npm run dev                   # Fastify on :8080

# dashboard (second terminal)
cd dashboard
cp .env.example .env.local    # point DATABASE_PATH at the bot's SQLite file
npm install && npm run build
npm start                     # :3001
```

The schema applies automatically on first boot; there is no separate migration
command. `bot/src/db.ts` runs versioned migrations (recorded in `schema_version`)
and then backfills.

Install the local pre-commit gate once per clone (typecheck + unit tests):

```bash
./scripts/install-hooks.sh
```

## Testing

```bash
(cd bot && npx tsc --noEmit && npm test)                          # 125 parser + 180 unit + 32 OCR + 14 signature + 13 maintenance
(cd bot && npx tsx tests/e2e-journey.test.ts)                     # 68 e2e
(cd dashboard && npx tsc --noEmit && npm test && npm run build)   # 36 + 50 security + 15 sequences + 24 route tests
(cd dashboard && npm run test:browser)                            # Playwright (auth, track, bulk, buckets)
(cd dashboard && npm run test:audit)                              # contrast + touch targets
```

CI runs all of the above on every push and pull request —
see [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Deploying

See [`DEPLOY_RUNBOOK.md`](DEPLOY_RUNBOOK.md). The short version, **in this order**:

```bash
./scripts/deploy.sh website     # static site
./scripts/deploy.sh bot         # bot source + restart
./scripts/deploy.sh dashboard   # rebuild on the VM, then restart
```

Build before restart, always. A broken build must never reach the running service.
The dashboard deploy keeps the previous `.next` in `.next.prev` and restores it
when the build fails, so a compile error cannot leave a half-written build for
the next restart.

## Security

Report vulnerabilities to **security@datadab.com**, not a public issue.
See [`SECURITY.md`](SECURITY.md). The most recent review is in
[`docs/reports/`](docs/reports/).

Session tokens are hashed at rest, login codes are bound to the requesting
browser, order queries are seller-scoped by the data layer, and the dashboard CSP
is nonce-based. Nightly backups are l

## Doc: `DEVELOPMENT_PLAN.md`
# Development Plan — DM Order Desk for WhatsApp Sellers
**Codename:** `orderdesk` · **Verdict:** Needs validation → manual pilot first (7.0) · **Owner:** Amit · **Created:** 2026-08-22

## Positioning
Order desk for Indian Instagram/WhatsApp chat-commerce sellers: captures orders from chats, tracks paid/unpaid/shipped, sends payment reminders, nightly digest. Replaces spreadsheet/Notion chaos.

- **Price:** ₹499/mo (pilot, first 500) → ₹999/mo GA; annual pilot option ₹4,990 (≈10 months for 12)
- **Platform v1:** WhatsApp-only via official WhatsApp Cloud API (Meta-compliant). No Instagram DM automation in v1 (ToS risk).
- **Gate to build:** 5 sellers complete a 2-week *manual* pilot at ₹499/mo; ≥3 renew/continue → build the bot.

## Phase 0 — Manual Pilot ("processize", weeks 1–2) — NO CODE
Per validate-idea: sell the outcome manually before automating.
1. Recruit 5 sellers from Indian reseller Telegram groups + r/SomebodyMakeThis thread (reddit.com/r/SomebodyMakeThis/comments/1vsv7at)
2. Each seller forwards order screenshots/messages to your WhatsApp; you maintain their status sheet and send them a nightly summary + payment reminders by hand
3. Instrument everything: time spent per seller, which statuses matter, what they ask for that the sheet can't answer
4. ✅ Gate: ≥3 of 5 still active & paying after 2 weeks → Phase 1. ❌ → kill or pivot to paid Notion-template + service

## Stack (skills: `whatsapp-automation` · self-hosted OSS)
| Layer | Choice | Rationale |
|---|---|---|
| Bot backend | Node.js (TypeScript) on a single small VM (Oracle Always-Free / Hetzner) | Always-on webhook; no serverless sleep |
| WhatsApp | Meta WhatsApp Cloud API | Official = no ban risk; template messages for reminders |
| DB/Auth | **SQLite** (better-sqlite3, WAL) + WhatsApp-code login | Zero-cost, zero-ops, never pauses; one file to back up. Dashboard shares the file on the same host |
| Dashboard | Next.js + Tailwind, same VM behind Caddy | No Vercel dependency; responsive web ≈ app for sellers |
| NLU | Rule-based first (keyword/intent regex on forwarded messages), LLM fallback later | Deterministic > clever for order parsing v1 |
| Payments (India) | Razorpay subscription links + webhook | UPI/auto-debit reality in India |
| Digests | node-cron in-process → Cloud API template message | No external scheduler |
| Backups | Litestream → S3-compatible | One-file DB streams cheaply |

## Data Model
```
sellers(id, wa_number, name, plan, razorpay_sub_id, timezone)
orders(id, s

[Snapshot excerpt: first 2500 of 5089 chars. The rest is only readable when the local repo is available.]

## Doc: `OUTREACH.md`
# Outreach Kit — orderdesk (pilot recruitment v2)
**Goal:** 500 sellers paying ₹499/mo. The bot is built and deployed — you're selling
a working tool with white-glove support, not a promise. Every CTA points at the
landing page waitlist form (`yourdomain.in`) or a direct `wa.me` chat.

**Voice rules (from cold-email skill):**
- Lead with *their* world, not your product. "You/आप" dominates.
- One ask per message, low friction ("wanna try it on your next order?")
- Specifics beat adjectives: "₹1,850 from Priya" not "track orders easily"
- Hinglish is correct here — write like sellers actually text

---

## 1 · Telegram/Facebook group post (Hinglish)
> Sellers — quick question: रात को 11 बजे तक पता होता है कि आज के कितने payments
> pending हैं? Exact names के साथ?
>
> If that takes scrolling/chai-पे-चर्चा, I built something small:
>
> 📩 Buyer का order message अपने orderdesk number पर **forward** करो — done
> ✅ PAID 104 / SHIP 104 — one word, order updated
> 🔔 24 घंटे से पुराने unpaid orders पर buyer को automatic UPI reminder
> 📋 हर रात 9:30 पर full हिसाब आपके WhatsApp पर
>
> No app, no spreadsheet. Setup 5 min. First 500 sellers get ₹499/mo locked forever
> (बाद में ₹999). I'm taking only 5 so each gets proper hand-holding.
>
> Interested? Drop your number → [link] or DM.

## 2 · Pure Hindi variant (for Devanagari-first groups)
> रीसेलर्स के लिए एक छोटा टूल बनाया है:
>
> ग्राहक का ऑर्डर मैसेज WhatsApp पर फॉरवर्ड कीजिए — नाम, नंबर, रकम अपने-आप दर्ज।
> "PAID 104" लिखिए तो स्टेटस अपडेट। 24 घंटे से unpaid ऑर्डर पर ग्राहक को अपने-आप
> UPI रिमाइंडर। रात में पूरे दिन का हिसाब।
>
> कोई ऐप नहीं, कोई रजिस्टर नहीं — सब आपके WhatsApp में। ₹499/महीना (पहले 500
> सेलर्स, हमेशा के लिए यही रेट)। ज़्यादा जानकारी: [link]

## 3 · Personal DM to a seller you've actually seen (highest reply rate)
> Hi <name> — saw your <kurti/saree/bakery> page, the <specific piece> collection
> was lovely.
>
> Random question: how do you keep track of who's paid and who hasn't? Asking
> because I built a tiny WhatsApp tool for exactly that — forward the order, one
> word to mark paid, buyers get gentle UPI reminders automatically.
>
> Trying it on your next real order takes 5 minutes and costs nothing to test.
> Want me to set you up?

*Why this works: the observation is theirs, the ask costs them nothing, and
"your next real order" makes testing concrete instead of hypothetical.*

## 4 · Reddit follow-up — r/SomebodyMakeThis thread 1vsv7at
> Update from the person building this: the automated v

[Snapshot excerpt: first 2500 of 4780 chars. The rest is only readable when the local repo is available.]

## Doc: `PRODUCT_SCREENS.md`
# Product Plan — Screen by Screen · `orderdesk`
**Companion to:** DEVELOPMENT_PLAN.md · **Skills applied:** `frontend-design` (anthropics), `ux-designer`, `whatsapp-automation`

Two surfaces, two jobs:
1. **WhatsApp chat** — the seller's *primary* UI. Most days they never open the web app.
2. **Web dashboard** (mobile-first Next.js) — for when chat isn't enough: history, filters, money views.

## Visual Direction — "Railway Ticket"
Indian sellers read status at a glance from railway tickets/PNR boards: dense, stamped, unambiguous. That's the vernacular: ticket-chip statuses, marigold accents, bilingual labels.

**Tokens**
| Token | Value | Use |
|---|---|---|
| `--board` | #0F2E2B | Deep platform-board green — dashboard header/hero |
| `--paper` | #FAF8F4 | Content background (warm, ledger-like) |
| `--marigold` | #E8A13A | Primary action, unpaid alerts |
| `--paid` | #1F7A5C | PAID chip |
| `--sent` | #3E6B8C | SHIPPED chip |
| `--alert` | #C24545 | Cancelled / failed |
| Display type | Baloo 2 (700) | Headers, big numbers — Devanagari-friendly |
| Body/UI + Hindi | Noto Sans (+ Noto Sans Devanagari) | All text; EN/HI toggle everywhere |

**Signature element:** status chips rendered as *ticket stubs* (dashed perforation edge): `● PAID` reads like a confirmed reservation. Same chips appear in WhatsApp digest messages (as unicode-styled text) so the mental model carries across surfaces.
**Rules:** amounts always in ₹ with Indian digit grouping (₹12,450) · every screen works one-handed on a ₹8K Android · Hinglish microcopy where it's natural ("3 orders pending payment").

---

## Surface A · WhatsApp Conversation Spec (the real "screens")
Message flows, not pages. Each gets a fixed format the seller learns once.

### A1 · Order confirmation reply (bot → seller, instant)
```
✅ Order #104 captured
Customer: Priya (via fwd)
Items: 2× kurti (M), 1× dupatta
Amount: ₹1,850 — PENDING
Reply: PAID 104 / SHIP 104 / CANCEL 104
```
- **Job:** confirm the parse. One-word corrections accepted ("no, 1850" → bot re-confirms).
- Unparsable forward → "I couldn't read this one. Send as: NEW ORDER, item, amount" (coaching, never silent failure).

### A2 · Status command replies
`PAID 104` → `💰 #104 Priya marked PAID · ₹1,850 today` (+ running day total after 1st payment).
`LIST` → compact list grouped by status, ≤10 lines, truncated with "…see all in dashboard".

### A3 · Payment reminder (bot → buyer, via approved utility template)
```
Namaste Priya 🙏
Your order #104 from [Sel

[Snapshot excerpt: first 2500 of 6419 chars. The rest is only readable when the local repo is available.]
