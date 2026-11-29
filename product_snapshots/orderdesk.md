# Product Snapshot: OrderDesk (`orderdesk`)

- **Stage:** launched
- **URL:** https://orderdesk.space
- **Tagline:** WhatsApp order book and web dashboard for Indian Instagram and WhatsApp resellers (₹499/mo early, then ₹999/mo).
- **Detected Stack:** unknown

## Notes
Hindi/English WhatsApp commands (PAID 104 / भुगतान 104), Meta template payment reminders, nightly digest. AI never marks orders paid without seller confirmation.

## Documentation Files
- `AGENTS.md`
- `DEPLOY_RUNBOOK.md`
- `DEVELOPMENT_PLAN.md`
- `GCP_SETUP.md`
- `OCR_SETUP.md`
- `OUTREACH.md`
- `PRODUCT_SCREENS.md`
- `README.md`
- `SECURITY.md`
- `.agents/skills/analyze-feature-requests/SKILL.md`
- `.agents/skills/build-dashboard/SKILL.md`
- `.agents/skills/instrument-product-analytics/SKILL.md`
- `.agents/skills/instrument-product-analytics/references/COMMANDMENTS.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-android.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-angular.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-astro-hybrid.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-astro-ssr.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-astro-static.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-astro-view-transitions.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-django.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-expo.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-fastapi.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-flask.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-laravel.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-next-app-router.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-next-pages-router.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-nuxt-3-6.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-nuxt-4.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-php.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-python.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-native.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-react-router-6.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-react-router-7-data.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-react-router-7-declarative.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-react-router-7-framework.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-tanstack-router-code-based.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-react-tanstack-router-file-based.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-ruby-on-rails.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-ruby.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-sveltekit.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-swift.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-tanstack-start.md`
- `.agents/skills/instrument-product-analytics/references/EXAMPLE-vue-3.md`
- `.agents/skills/instrument-product-analytics/references/android.md`
- `.agents/skills/instrument-product-analytics/references/angular.md`
- `.agents/skills/instrument-product-analytics/references/astro.md`
- `.agents/skills/instrument-product-analytics/references/configuration.md`
- `.agents/skills/instrument-product-analytics/references/django.md`
- `.agents/skills/instrument-product-analytics/references/dotnet.md`
- `.agents/skills/instrument-product-analytics/references/elixir.md`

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

## Doc: `AGENTS.md`
# orderdesk: Agent Overview

**Reconciled 20 Nov 2026.** The VM's HEAD tracks `origin/master` (`reconcile_remote_git` in `deploy.sh` keeps it there; its working tree still lags for files that are not in a deployed tree, e.g. this file, until the VM pulls); bot, dashboard and OCR active; live phone CONNECTED/CLOUD_API/GREEN. Billing is production-proven (one real ₹499 charge, 2 Nov). Since the 5 Nov pass: Login is in the top nav on every marketing page, every CTA opens WhatsApp instead of collecting a lead, and the bot honours STOP/START. The 20 Nov pass was visual and copy only: every marketing page and every dashboard screen was rendered with Playwright at four widths and fixed against one design language (see `audits/2026-11-visual-pass/README.md`). Unresolved items below are not claims of approval or completion.

## What it is

WhatsApp order desk for Indian Instagram/WhatsApp resellers. Forward a chat message and the order is captured. One-word commands (PAID 104 / भुगतान 104) update status. Auto-reminders via approved Meta templates, a nightly digest, and a web dashboard.

**Pricing:** ₹499/mo pilot (first 500 sellers, locked) then ₹999/mo GA. **7×24h free trial**, then lock until Razorpay Autopay. No grace day.
**Templates:** 42 APPROVED (payment/digest/buyer-reply/trial v1/trial v2/retry × 7) plus `subscriptionactivatedv1` and `trialpausedv1` submitted 9 Nov 2026 and PENDING. Live WABA holds 57 incl. an unused `hello_world` sample.
**Legal entity:** DATADAB LLP, LLPIN AAD-9765.

---

## Architecture

Single GCP e2-micro (us-central1), Caddy fronting three hosts:

```
orderdesk.space      -> website/      (static)
wa.orderdesk.space   -> bot :8080     (Fastify, Node 22, node:sqlite)
app.orderdesk.space  -> dashboard :3001 (Next.js 16.4.4, React 19, custom CSS)
                        ocr :8081      (RapidOCR, localhost only)
SQLite /var/lib/orderdesk/orders.db (WAL, shared by both processes)
```

Security: IAP-only SSH, no public SSH port, HTTPS via Caddy auto-cert, OCR bound to 127.0.0.1 with a shared token.

---

## Stack

| Layer | Choice |
|---|---|
| Bot | Node 22, TypeScript, Fastify |
| DB | SQLite via `node:sqlite` (no native modules, one file to back up) |
| Dashboard | Next.js 16.4.4, React 19, custom CSS (no Tailwind) |
| WhatsApp | Meta Cloud API, Graph v25.0 |
| Payments | Razorpay Subscriptions (India only) |
| Email | Mailgun, `mail.datadab.com` |
| Auth | WhatsApp-code login (no SMS cost) |

---

## Layout

```
bot/src/          serve

[Truncated at 2500 characters]

## Doc: `DEPLOY_RUNBOOK.md`
# orderdesk bot + dashboard — Deployment Runbook (self-hosted, OSS stack)

**Stack:** Node.js + SQLite (better-sqlite3) + Fastify bot + Next.js dashboard,
one Linux VM behind Caddy. No Supabase, no Vercel, no paid platform services.

**VM options:**
- **GCP Always-Free e2-micro** — recommended, see `GCP_SETUP.md` for the exact commands, then continue at §1 below
- Any ~€4 VPS (Hetzner etc.) if you outgrow the free tier

## 1 · VM setup (~15 min)
```bash
# Node 20
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash - && sudo apt install -y nodejs git caddy
sudo mkdir -p /var/lib/orderdesk && sudo chown $USER /var/lib/orderdesk
git clone <your-repo> ~/orderdesk && cd ~/orderdesk

# Bot
cd bot && npm ci && cp .env.example .env   # fill in per §2 below

# Seed your pilot seller (idempotent)
DATABASE_PATH=/var/lib/orderdesk/orders.db npm run seed -- "+9198xxxxxx" "Shop Name"
cd ..

# Dashboard
cd dashboard && npm ci && cp .env.example .env.local  # point DATABASE_PATH at the same file
npm run build
```

## 2 · Meta WhatsApp Cloud API
### 2a · App & numbers
1. developers.facebook.com → Create App → Business → add WhatsApp product
2. WhatsApp → API Setup: note **Phone number ID**
3. App Settings → Basic: copy **App secret**
4. Webhooks come after first boot (§3)

### 2b · Permanent token (⚠️ 24h tokens die mid-pilot)
1. business.facebook.com → Business Settings → Users → System Users → Add
2. Grant your app **whatsapp_business_messaging**
3. Generate token (never expires) → put in `bot/.env` as `WHATSAPP_TOKEN`

### 2c · Message templates (⚠️ REQUIRED for reminders/digests)
Buyers never message the bot, so buyer-facing sends MUST be approved templates
or Meta rejects them (error 131047). Create & submit in WhatsApp Manager:

**paymentreminderv1** (Utility · English)
```
{{1}} नमस्ते! Order {{2}} from {{3}} — {{4}} is awaiting payment.
Pay via UPI: {{5}}
Reply here if any questions.
```
**paymentreminderv1_hi** (Utility · Hindi)
```
नमस्ते {{1}}! आपका ऑर्डर {{2}} ({{3}}) — {{4}} भुगतान बाकी है।
UPI से भुगतान करें: {{5}}
कोई सवाल हो तो यहीं रिप्लाई करें।
```
Variable order in code (`bot/src/orders.ts`, `dashboard/app/api/remind`):
`[customer_name, "#ref", shop_name, amount, upi_id]`.

**dailydigestv1** (Utility · English) — nightly summary to the SELLER
```
📋 {{1}}
New orders: {{2}} · Collected: {{3}}
Unpaid: {{4}} orders ({{5}}), oldest {{6}}h.
Reply LIST for details or REMIND <order#> to nudge buyers.
```
Variable order: `[shop+date, newOrders, collec

[Truncated at 2500 characters]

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

[Truncated at 2500 characters]

## Doc: `GCP_SETUP.md`
# orderdesk on GCP Always-Free (e2-micro) — condensed setup

Oracle alternative. One e2-micro VM runs bot + dashboard + Caddy per DEPLOY_RUNBOOK.md.
**Cost: ₹0 forever** if you stay on the Always-Free SKU.

## 0 · Know the limits (so nothing surprises you)
- Always-Free `e2-micro` is **US regions only**: `us-central1` / `us-east1` / `us-west1`
  (fine — sellers never notice; the bot acks webhooks instantly)
- 1 GB RAM → we add swap below
- ~1 GB/mo egress → set the billing alert in step 1; pilot traffic lands well under
- Needs a billing account (card) — the e2-micro itself bills ₹0; alerts catch any drift

## 1 · Project & guardrails
```bash
gcloud projects create orderdesk-prod --name="orderdesk"
gcloud config set project orderdesk-prod
gcloud billing projects link orderdesk-prod --billing-account=<BILLING_ID>

# Budget alarm so you NEVER pay silently
gcloud billing budgets create \
  --billing-account=<BILLING_ID> \
  --display-name="orderdesk-alert" \
  --budget-amount=100INR \
  --threshold-rule=percent=0.5 --threshold-rule=percent=1.0
```

## 2 · The VM
```bash
gcloud compute instances create orderdesk \
  --zone=us-central1-a \
  --machine-type=e2-micro \
  --image-family=ubuntu-2204-lts --image-project=ubuntu-os-cloud \
  --boot-disk-size=30GB \
  --tags=orderdesk

# Firewall: web only
gcloud compute firewall-rules create orderdesk-web \
  --allow=tcp:80,tcp:443 --target-tags=orderdesk
# SSH via IAP (no public SSH port at all)
gcloud compute firewall-rules create allow-ssh-iap \
  --allow=tcp:22 --source-ranges=35.235.240.0/20 --target-tags=orderdesk

gcloud compute instances add-metadata orderdesk \
  --metadata=enable-oslogin=TRUE
```

## 3 · First boot: swap + updates
```bash
gcloud compute ssh orderdesk --zone=us-central1-a --tunnel-through-iap

sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
sudo sysctl vm.swappiness=10
sudo apt update && sudo apt full-upgrade -y
```
Then continue from **DEPLOY_RUNBOOK.md §1** (Node 20, git clone, seed, build).

## 4 · DNS + Caddy
- Add A records: `wa.yourdomain.in` and `app.yourdomain.in` → the VM's external IP
  (`gcloud compute instances describe orderdesk --zone=... --format='get(networkInterfaces[0].accessConfigs[0].natIP)'`)
- Caddyfile exactly as runbook §4 — Caddy fetches HTTPS certs automatically.
  Note: Meta requires HTTPS for webhook callbacks — don't skip DNS first.

## 5 · Ops note

[Truncated at 2500 characters]
