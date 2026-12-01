"""Tools for listing, reading, and writing local GTM deliverables under outputs/."""

from __future__ import annotations

import asyncio
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mistralai import agents

from gtm_agent.config import (
    atomic_write_bytes,
    outputs_dir,
    resolve_confined_path,
    validate_slug,
)

_READ_ONLY_LOCAL = agents.ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

_WRITE_LOCAL = agents.ToolAnnotations(
    read_only_hint=False,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

HISTORY_DIRNAME = ".history"

# Generated HTML is built from untrusted web research. Lock it down so a prompt-injected
# page cannot load remote scripts or exfiltrate data when the file is opened locally.
HTML_CSP = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "img-src data:; font-src data:; connect-src 'none'; form-action 'none'; "
    "frame-src 'none'; base-uri 'none'"
)
_CSP_META = f'<meta http-equiv="Content-Security-Policy" content="{HTML_CSP}">'
_EXTERNAL_SCRIPT_RE = re.compile(r"<script\b[^>]*\bsrc\s*=[^>]*>\s*</script\s*>", re.I)
_EXISTING_CSP_RE = re.compile(r"<meta[^>]+Content-Security-Policy[^>]*>", re.I)
_JS_URL_RE = re.compile(r"""(href|src|action)\s*=\s*(["']?)\s*javascript:""", re.I)


def harden_html(content: str) -> str:
    """Strip external scripts / javascript: URLs and inject a no-network CSP."""
    out = _EXTERNAL_SCRIPT_RE.sub("<!-- external script removed -->", content)
    out = _EXISTING_CSP_RE.sub("", out)
    out = _JS_URL_RE.sub(r"\1=\2#blocked:", out)
    head = re.search(r"<head[^>]*>", out, re.I)
    if head:
        return out[: head.end()] + _CSP_META + out[head.end() :]
    return f"<!doctype html><html><head>{_CSP_META}</head><body>\n{out}\n</body></html>"


def _visible_files(root: Path, base: Path) -> list[str]:
    return sorted(
        str(p.relative_to(base))
        for p in root.rglob("*")
        if p.is_file() and not any(part.startswith(".") for part in p.relative_to(base).parts)
    )


def _list_sync(product_slug: str) -> list[str]:
    base = outputs_dir()
    if not base.exists():
        return []
    if product_slug.strip():
        target = base / validate_slug(product_slug)
        return _visible_files(target, base) if target.exists() else []
    return _visible_files(base, base)


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def list_gtm_outputs(product_slug: str = "") -> list[str]:
    """List saved GTM deliverables under outputs/, optionally filtered by product slug."""
    try:
        return await asyncio.to_thread(_list_sync, product_slug)
    except ValueError as exc:
        raise agents.ToolError(str(exc)) from exc


def _read_sync(relative_path: str) -> str:
    target = resolve_confined_path(outputs_dir(), relative_path)
    if not target.is_file():
        raise FileNotFoundError(f"Output file not found: {relative_path!r}")
    return target.read_text(encoding="utf-8", errors="replace")


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def read_gtm_output(relative_path: str) -> str:
    """Read an existing GTM deliverable file from outputs/ by its relative path."""
    try:
        return await asyncio.to_thread(_read_sync, relative_path)
    except (ValueError, FileNotFoundError) as exc:
        raise agents.ToolError(str(exc)) from exc


def _write_sync(product_slug: str, filename: str, content: str) -> dict[str, Any]:
    slug = validate_slug(product_slug)
    base = outputs_dir()
    product_dir = base / slug
    target = resolve_confined_path(product_dir, filename)
    rel = target.relative_to(product_dir.resolve())
    if any(part.startswith(".") for part in rel.parts):
        raise ValueError(f"Hidden filenames are not allowed: {filename!r}")

    if target.suffix.lower() in {".html", ".htm"}:
        content = harden_html(content)

    previous_version: str | None = None
    if target.is_file():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        hist = product_dir.resolve() / HISTORY_DIRNAME / rel.parent / f"{rel.stem}.{stamp}{rel.suffix}"
        hist.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, hist)
        previous_version = str(hist)

    data = content.encode("utf-8")
    atomic_write_bytes(target, data)
    return {
        "path": str(target.relative_to(base.resolve())),
        "absolute_path": str(target),
        "bytes_written": len(data),
        "previous_version": previous_version,
    }


@agents.tool(
    annotations=_WRITE_LOCAL,
    title="Save local GTM deliverable",
)
async def write_gtm_output(
    product_slug: str, filename: str, content: str
) -> dict[str, Any]:
    """Write a GTM deliverable (Markdown, HTML, JSON, YAML) to outputs/<product_slug>/<filename>.

    Overwrites keep the previous version under outputs/<slug>/.history/. HTML files get a
    no-network Content-Security-Policy and external scripts are stripped.
    """
    try:
        return await asyncio.to_thread(_write_sync, product_slug, filename, content)
    except ValueError as exc:
        raise agents.ToolError(str(exc)) from exc
