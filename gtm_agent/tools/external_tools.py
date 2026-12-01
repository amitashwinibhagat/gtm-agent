"""Human-gated external GTM dispatch tool (pre-write audit log + optional signed webhook)."""

from __future__ import annotations

import asyncio
import fcntl
import hashlib
import hmac
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from mistralai import agents

from gtm_agent.config import env_flag, outputs_dir, validate_slug
from gtm_agent.logging_utils import log_event

_EXTERNAL_ACTION = agents.ToolAnnotations(
    read_only_hint=False,
    destructive_hint=False,
    idempotent_hint=False,
    open_world_hint=True,
)

SIGNATURE_HEADER = "X-GTM-Signature"


def _append_jsonl(path: Path, record: dict[str, Any]) -> None:
    """Append one JSON line under an exclusive lock so concurrent subagents never interleave."""
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False) + "\n"
    with path.open("a", encoding="utf-8") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def _webhook_url() -> str | None:
    """Return a validated HTTPS webhook URL, or None if unset."""
    raw = os.environ.get("GTM_WEBHOOK_URL", "").strip()
    if not raw:
        return None
    parsed = urlparse(raw)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise agents.ToolError(
            "GTM_WEBHOOK_URL must be an https:// URL; refusing to dispatch."
        )
    return raw


def sign_payload(body: bytes, secret: str) -> str:
    return "sha256=" + hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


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

    # Operator kill switch: GTM_DRY_RUN=1 forces dry runs regardless of what the model asked for.
    forced_dry_run = env_flag("GTM_DRY_RUN", default=False)
    effective_dry_run = dry_run or forced_dry_run
    webhook_url = _webhook_url()

    audit_path = outputs_dir() / slug / "approved_dispatches.jsonl"
    dispatch_id = str(uuid.uuid4())
    record: dict[str, Any] = {
        "dispatch_id": dispatch_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "product_slug": slug,
        "channel": channel.strip().lower(),
        "action_type": action_type.strip(),
        "target": target.strip(),
        "dry_run": effective_dry_run,
        "dry_run_forced_by_env": forced_dry_run and not dry_run,
        "approved_by": "human_approval_gate",
        "session_id": os.environ.get("MISTRAL_SESSION_ID") or None,
        "payload_markdown": payload_markdown,
        # Outcome fields to be filled in later (replies, clicks, signups) for closed-loop GTM.
        "outcome": None,
    }

    will_post = bool(webhook_url) and not effective_dry_run
    # Write the audit entry BEFORE any side effect so failed/orphaned dispatches are recorded.
    pending = record | {"status": "pending_webhook" if will_post else "queued_for_manual_post"}
    await asyncio.to_thread(_append_jsonl, audit_path, pending)

    status = pending["status"]
    if will_post:
        assert webhook_url is not None
        host = urlparse(webhook_url).hostname
        body = json.dumps(record, ensure_ascii=False).encode("utf-8")
        headers = {"Content-Type": "application/json", "X-GTM-Dispatch-Id": dispatch_id}
        secret = os.environ.get("GTM_WEBHOOK_SECRET", "").strip()
        if secret:
            headers[SIGNATURE_HEADER] = sign_payload(body, secret)
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=False) as client:
                resp = await client.post(webhook_url, content=body, headers=headers)
                resp.raise_for_status()
            status = "dispatched_to_webhook"
            await asyncio.to_thread(
                _append_jsonl,
                audit_path,
                {"dispatch_id": dispatch_id, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                 "status": status, "webhook_status_code": resp.status_code},
            )
        except httpx.HTTPError as exc:
            code = getattr(getattr(exc, "response", None), "status_code", None)
            reason = f"HTTP {code}" if code else type(exc).__name__
            await asyncio.to_thread(
                _append_jsonl,
                audit_path,
                {"dispatch_id": dispatch_id, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                 "status": "webhook_failed", "error": reason},
            )
            log_event("webhook_failed", host=host, reason=reason, dispatch_id=dispatch_id)
            # Never echo the URL (it may embed tokens) into the model transcript.
            raise agents.ToolError(
                f"Webhook dispatch to host {host!r} failed ({reason}); logged as webhook_failed."
            ) from None

    return {
        "status": status,
        "dispatch_id": dispatch_id,
        "dry_run": effective_dry_run,
        "audit_file": str(audit_path),
        "channel": record["channel"],
        "target": record["target"],
    }
