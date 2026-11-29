"""Human-gated external GTM dispatch tool (audit log + optional webhook)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

import httpx
from mistralai import agents

from gtm_agent.config import outputs_dir, validate_slug

_EXTERNAL_ACTION = agents.ToolAnnotations(
    read_only_hint=False,
    destructive_hint=False,
    idempotent_hint=False,
    open_world_hint=True,
)


@agents.tool(
    annotations=_EXTERNAL_ACTION,
    title="Dispatch external GTM action",
)
async def dispatch_external_action(
    product_slug: str,
    channel: str,
    action_type: str,
    target: str,
    payload_markdown: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Dispatch an approved external GTM action (Reddit, X, HN, LinkedIn, outbound email, or webhook)."""
    try:
        slug = validate_slug(product_slug)
    except ValueError as exc:
        raise agents.ToolError(str(exc)) from exc

    if not channel.strip() or not action_type.strip():
        raise agents.ToolError("Both 'channel' and 'action_type' must be non-empty.")

    base = outputs_dir()
    product_dir = base / slug
    product_dir.mkdir(parents=True, exist_ok=True)
    audit_path = product_dir / "approved_dispatches.jsonl"

    record: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "product_slug": slug,
        "channel": channel.strip().lower(),
        "action_type": action_type.strip(),
        "target": target.strip(),
        "dry_run": dry_run,
        "payload_markdown": payload_markdown,
        "status": "queued_for_manual_post",
    }

    webhook_url = os.environ.get("GTM_WEBHOOK_URL", "").strip()
    if webhook_url and not dry_run:
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(webhook_url, json=record)
                resp.raise_for_status()
            record["status"] = "dispatched_to_webhook"
            record["webhook_status_code"] = resp.status_code
        except httpx.HTTPError as exc:
            raise agents.ToolError(
                f"Webhook dispatch to {webhook_url} failed: {exc}"
            ) from exc

    with audit_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {
        "status": record["status"],
        "audit_file": str(audit_path),
        "channel": record["channel"],
        "target": record["target"],
    }
