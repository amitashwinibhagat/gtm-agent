# Product Snapshot: DataDab (`datadab`)

- **Stage:** service-business
- **URL:** https://www.datadab.com
- **Tagline:** B2B SaaS AI visibility (GEO) and messaging agency ($499–$18,000 fixed audits/rebuilds; $9,000/mo content system).
- **Detected Stack:** unknown

## Notes
One-person diagnostic-first agency for $3M–$50M B2B SaaS companies, with free tools and research index as front door.

## Documentation Files
- `AGENTS.md`
- `.commandcode/taste/taste.md`
- `.zwork/artifacts/8b8da451-3c26-44d6-8dff-92c53c9c4bb6/STATUS-2026-10-26.md`
- `.zwork/review-2026-11-25/R-baseline-git-status.txt`
- `.zwork/review-2026-11-25/R-baseline-sha256.txt`
- `.zwork/review-2026-11-25/R-parse-312.txt`
- `.zwork/review-2026-11-25/R-parse-39.txt`
- `.zwork/review-2026-11-25/R-sandbox-probe2.txt`
- `.zwork/review-2026-11-25/R-tracked-py.txt`
- `.zwork/review-2026-11-25/C-noplan/01-x/draft.md`
- `blog/content/adapters/storage/ghost-storage-cloudinary/README.md`
- `blog/content/adapters/storage/ghost-storage-cloudinary/plugins/README.md`
- `blog/content/themes/Source-main/README.md`
- `blog/content/themes/genki-master/README.md`

## Recent Commits
- `350bd49 gitignore follow-up: drop the remaining s4/s5 captures from the index (files stay on disk)`
- `2bb6407 gitignore: raw captures for s4 and s5 arms stay out of git, per the protocols`
- `618f3cc d2: hold the arm; keep the deepened study and its infographics local-only`
- `11397f9 DNS: remove Stripe custom-email-domain records for datadab.com, with a revert kit`
- `62f000a DNS: remove orphaned Resend sending-domain records for send.datadab.com, with a revert kit`
- `1436cb6 studies register: category note on expert-quote platform terms bans; d2 held`
- `7b9db48 d2: terms read before publication; Featured and Qwoted end on explicit automated-access bans; arm held, not published`
- `975f928 d2: widening attempt recorded; no fourth platform passes the rule from its own pages`
- `ea82b55 d2 expert-quote platforms: curated study and local build, three platforms (not deployed)`
- `ef23c1e d2: dated amendment excluding ResponseSource (press-release distribution) and recording the size of the arm`

## Doc: `AGENTS.md`
# AGENTS.md

> **Last updated 2026-11-27** — Live editorial state is [`docs/content-drafts/STATUS-2026-10-26.md`](docs/content-drafts/STATUS-2026-10-26.md); this file keeps durable rules. **2026-11-27:** queue verified to **15 Jan 2027** (24 scheduled, 0 undated publishable drafts); **OpenRouter** (`nvidia/nemotron-3-ultra-550b-a55b:free`) wired and live-verified as the independent fallback for email triage **and** audit tools (Xiaomi still `402`), retired `opencode_*` keys removed from `/etc/datadab/audit_ai.php`; audit outage post-mortems moved to [`docs/ops/audit-tools-outages.md`](docs/ops/audit-tools-outages.md); Ghost `screen.css` CR round 5 drift reconciled; GitHub Actions + CircleCI synced; PHP 8.5 `curl_close()` deprecations removed; 288 gitignored files untracked; legacy backup crons removed on the VPS. Earlier (2026-11-17): queue verified to 5 Jan 2027 with **zero undated buffer**; January slate drafted in [`docs/plans/2026-11-17-january-slate-2027.md`](docs/plans/2026-11-17-january-slate-2027.md) (180-day citation series + denominator lesson; the 180-day dataset found and pinned at `data/research/ai-citation-daily/`); quarterly comparison re-verify booked as scheduled task `datadab-quarterly-comparison-reverify`; Dec–Feb program plan at [`docs/plans/2026-11-17-traffic-ai-visibility-links-program.md`](docs/plans/2026-11-17-traffic-ai-visibility-links-program.md). Recent: `capture_shots.py` for screenshot-led posts, the `"publish": "auto"` trap (it publishes, it does not schedule), card-alt loss on manifest rebuilds. Earlier: **audit tools had been silently broken for months; fixed and now watched.** A 2026-08-20 refactor moved PHP into `lib/` but kept the old `__DIR__` include paths, so every audit worker fatal'd; the same class of bug hid the agent audit's browser. The provider chain had **no working fallback**, and `x-opencode-session` is required (→ **400 before the key is checked**, masking expired keys). **Read "Audit Tools" + "Health checks + credential rotation" before touching `/etc/datadab/audit_ai.php` or rotating a key.** Gallery: **25 tools**; LLM time budget `LLM_TIMEOUT_MS` (`ops/cloudflare/ai-tool-template/src/lib/llm.js:217`).
>
> **Earlier (2026-10-21):** German + French variants live; money pages re-grounded; C1–C4 hub-listed; 27 cite boxes swept, 0 uncapped; paid research placements live.

## Cloudflare Workers: AI tools, gallery, redirects

One Worker `datadab-ai-tools` (`ops/cloudflare/ai-tools/`, routes `www.datadab.com/api

[Truncated at 2500 characters]

## Doc: `.commandcode/taste/taste.md`
- Prefers keeping repos lean by removing unnecessary/stale files, folders, caches, and support files. Confidence: 0.7


## Doc: `.zwork/artifacts/8b8da451-3c26-44d6-8dff-92c53c9c4bb6/STATUS-2026-10-26.md`
# Content status: single source of truth

**Last updated:** 17 November 2026
**Supersedes:** the slot table in `docs/content-drafts/README.md` (July 2026), the
eight-week calendar in `docs/plans/content-restart-2026-10.md`, and the "next wave"
scheduling section of `docs/plans/2026-10-25-blog-calendar-next-wave.md`.

Read this page before any planning document in `docs/plans/`. Where a plan disagrees
with this page, this page is right, because it is the only one checked against the
production Ghost database on the date above.

## How to check this page yourself

Everything below was read from the production box on 17 November 2026, not from notes:

```bash
ssh root@[REDACTED_HOST] "mysql -N -B -e \"SELECT status,
  DATE_FORMAT(CONVERT_TZ(published_at,'+00:00','+05:30'),'%d %b %H:%i'), slug
  FROM ghost.posts WHERE status IN ('scheduled','draft') ORDER BY status, published_at;\""
```

## 1. Scheduled and shipping

15 posts `scheduled` as of 17 November 2026, weekdays only, through **5 January 2027**.
All 15 verified from the database: Ghost native `scheduled` at 10:00 IST, all on the house
template `custom-post-full-with-background-image`, all with a feature image and a tag,
0 with a newsletter attached, 0 duplicate days, 0 weekend emissions.

The 26 Oct → 17 Nov wave fired clean: **17 posts, every weekday, 10:00 IST, zero misses**
(`ai-sdr-or-chat-router` 26 Oct through `what-a-friction-point-is-and-how-to-find-yours`
17 Nov), weekends untouched. The scheduler is proven, not just configured.

| Date | Slug |
|---|---|
| 18 Nov | `saas-marketing-budget-template` |
| 19 Nov | `content-ideas-for-one-marketer` |
| 20 Nov | `concierge-migration-what-it-costs` |
| 23 Nov | `product-hunt-launch-guide` |
| 24 Nov | `the-click-does-not-follow-the-translation` |
| 26 Nov | `security-questionnaire-is-your-longest-sales-cycle` |
| 1 Dec | `how-a-contract-ends` |
| 3 Dec | `status-page-is-marketing-until-it-breaks` |
| 8 Dec | `30-days-between-pilot-and-contract` |
| 10 Dec | `what-you-can-budget-for-marketing-automation` |
| 15 Dec | `feedback-roadmaps-or-research` |
| 17 Dec | `b2b-software-tco-template` |
| 22 Dec | `twenty-prompt-ai-visibility-test` |
| 29 Dec | `customer-testimonial-questions-that-produce-proof` |
| 5 Jan | `ai-visibility-tool-rfp-template` |

Cadence drops to Tue/Thu from December by design; the empty Thu 24 and Thu 31 December
slots read as deliberate holiday gaps. **Next free weekday: 25 November 2026.** The queue
ends 5 January 2027 and there is n

[Truncated at 2500 characters]

## Doc: `.zwork/review-2026-11-25/R-baseline-git-status.txt`
?? .commandcode/
?? docs/content-drafts/parent-company-page-copy-2026-11-05.md
?? scripts/leads/
