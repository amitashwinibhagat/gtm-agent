#!/usr/bin/env bash
set -euo pipefail

cd ~/.gemini/antigravity/scratch/gtm-agent
mkdir -p logs
exec ~/.local/bin/uv run --env-file .env agents serve
