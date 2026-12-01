# GTM AI Agent Suite (Mistral Managed Agents)

A multi-agent Go-To-Market (GTM) system built on **Mistral Managed Agents** (`mistralai-agents`). It connects directly to your local software product codebases, conducts live competitor & ICP research, plans authentic Reddit/X/HN/LinkedIn community growth, authors decision-ready deliverables, and enforces human-in-the-loop approval gates before any external action.

## Architecture

- **Root Orchestrator** (`gtm-orchestrator` in `main.py`): Coordinates all work, runs specialists in parallel, and gates external dispatches with `permission_mode="ask"`.
- **Specialized Subagents** (`gtm_agent/subagents.py`):
  - `product-analyst`: Scans local repos/snapshots, READMEs, changelogs, and pricing docs for grounded product truth.
  - `market-icp-researcher`: Runs live web research for competitor battlecards, ICP/JTBD discovery, and outbound sales prep.
  - `community-growth-strategist`: Finds high-intent Reddit, X/Twitter, Hacker News, and LinkedIn threads and drafts disclosed, non-spammy replies and launch posts.
  - `gtm-asset-writer`: Compiles Markdown playbooks, outbound kits, and interactive HTML battlecards into `outputs/<product_slug>/`.

## Quickstart

```bash
cp .env.example .env
# Add your MISTRAL_API_KEY to .env
uv sync
```

## Register Your Software Products

A sample product (`sample-saas` at `./examples/sample-product`) is included so you can test immediately. Register your real local repositories:

```bash
uv run python main.py add-product my-app /path/to/my-app \
  --name "MyApp" \
  --url "https://myapp.com" \
  --tagline "One-line value prop" \
  --stage "ga"

uv run python main.py list-products
```

## Run Locally

Interactive multi-turn session:

```bash
uv run python main.py chat
# Or focus on a specific product:
uv run python main.py chat --product my-app
```

Single-shot prompt:

```bash
uv run python main.py run "Build a competitor battlecard, ICP profile, and 3-step outbound email sequence for sample-saas."
```

### Example Prompts
- **Competitor Battlecard + ICP + Outbound Kit**:
  > "Analyze `sample-saas`, research its top 3 competitors, define the primary ICP & switching triggers, and save an interactive HTML battlecard plus a 3-email outbound sequence to `outputs/`."
- **Community & Social Growth Plan**:
  > "Find active Reddit and Hacker News discussions where teams struggle with release notes/changelogs, design a 2-week give-before-ask warmup plan, and draft 5 disclosed, helpful replies for `sample-saas`."
- **Portfolio-wide GTM Audit**:
  > "List all registered products, compare their positioning and stages, and recommend which product to prioritize for a Show HN launch this month."

## Approval Gates

A server-side `PermissionPolicy` (`permission_mode="auto"`, `default="ask"`) enforces the same rules in both Vibe Code Web (browser) and the local CLI:
- **Auto-allowed**: `agents.spawn`, all read-only product/web/output tools, and local draft writes under `outputs/`.
- **Strict mode (`--strict-approvals`)**: Also prompts before writing any file to `outputs/`.
- **Always human-gated**: `dispatch_external_action` (and any unknown tool) always pauses (`agents.Blocked`) for `[a]llow / [d]eny` confirmation before logging to `outputs/<slug>/approved_dispatches.jsonl` (and optionally POSTing to `GTM_WEBHOOK_URL`).

## Mac-Hosted Worker (`agents serve`) — Direct Local Repo & Output Access

To use the Mistral Studio browser UI (`https://chat.mistral.ai/managed-agents/gtm-orchestrator`) while reading your live `~/Projects` repos and writing deliverables straight to `~/Projects/gtm-outputs/<product_slug>/`:

- Set `GTM_OUTPUT_DIR=~/Projects/gtm-outputs` in `.env`.
- Run `scripts/serve_mac.sh` (managed automatically by `~/Library/LaunchAgents/com.amit.gtm-agent.plist`).
- To pull deliverables from an older cloud session: `uv run python main.py pull-outputs <session_id>`.

## Deploy to Mistral Cloud VM (`agents deploy`)

1. Sync local codebase snapshots so the cloud container has product context even without your Mac's filesystem:
   ```bash
   uv run python main.py sync-products
   ```
2. Commit & push to your GitHub repository (including `product_snapshots/`).
3. Serve on your own machine (`agents serve`) or deploy managed on Mistral Studio (`agents deploy`):
   ```bash
   uv run --env-file .env agents serve
   # or
   uv run --env-file .env agents deploy
   uv run --env-file .env agents chat gtm-orchestrator
   ```
4. Optionally set `GTM_ENABLE_GITHUB_CONNECTOR=1` if you have connected the GitHub connector in Mistral Studio.

## Safety, Cost & Compliance Controls

- **Snapshots are redacted**: `sync-products` skips hidden dirs, secrets, and ops runbooks (`AGENTS.md`, `CLAUDE.md`, `*deploy*`, `*runbook*`, `*security*`, `*audit*`, ...), picks docs by `docs_globs`, strips IPs, SSH commands, key ids, UUIDs, personal emails and home paths, and records the source git SHA + sync time. Always re-run it before deploying.
- **Snapshot reads are section-addressable**: in cloud mode `scan_product_repo` returns a ~2k-char summary plus a section index; `read_product_file` takes a section name (e.g. `CHANGELOG.md`) and pages long content via `start_char`.
- **Web**: SSRF guard allows only globally-routable IPs (CGNAT/Tailscale blocked), pins the resolved IP, caps redirects at 4; results are cached (`GTM_WEB_CACHE_TTL_SECONDS`) and paid calls are capped (`GTM_PAID_CALLS_PER_HOUR`); 404/410 never trigger paid scrapes. Fetched text is wrapped in untrusted-content markers.
- **Dispatch**: audit entry is written *before* the webhook POST (`pending_webhook` → `dispatched_to_webhook` / `webhook_failed`); `GTM_WEBHOOK_URL` must be HTTPS; set `GTM_WEBHOOK_SECRET` for `X-GTM-Signature: sha256=...` HMAC; `GTM_DRY_RUN=1` forces dry runs; webhook URLs never appear in errors.
- **Outputs**: atomic writes, previous versions kept in `outputs/<slug>/.history/`, HTML gets a no-network CSP and external scripts stripped.
- **Compliance**: per-product `compliance_rules` in `products.yaml` (Klinote/HIPAA, NSE Swing Scanner/SEBI, EntryLedger/GST) are surfaced to every subagent.
- **Loops**: `GTM_MAX_ITERATIONS` (30), `GTM_SUBAGENT_MAX_ITERATIONS` (12), `GTM_MAX_CONCURRENT_SUBAGENTS` (4).
- **Logs**: structured JSON events on stderr (`GTM_LOG_LEVEL`).

## Cloud Secrets

On Mistral Cloud the web backends read workspace secrets `tavily_api_key`, `firecrawl_api_key`, `tinyfish_api_key`, which are declared in `gtm_agent/agent.py` (`WORKER_SECRETS`) and bound on every `agents deploy`. The model defaults to `deepseek-v4-1-flash-1017` because the container has no `.env`.

## Tests

```bash
uv run pytest -v
```
