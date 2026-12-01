#!/usr/bin/env bash
set -euo pipefail

# Resolve the repo root from this script's location so it works on any machine / checkout.
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p logs
exec "$(command -v uv || echo "$HOME/.local/bin/uv")" run --env-file .env agents serve
