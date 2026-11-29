"""Tools for listing, reading, and writing local GTM deliverables under outputs/."""

from __future__ import annotations

from typing import Any

from mistralai import agents

from gtm_agent.config import outputs_dir, resolve_confined_path, validate_slug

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


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def list_gtm_outputs(product_slug: str = "") -> list[str]:
    """List saved GTM deliverables under outputs/, optionally filtered by product slug."""
    base = outputs_dir()
    if not base.exists():
        return []
    if product_slug.strip():
        try:
            slug = validate_slug(product_slug)
        except ValueError as exc:
            raise agents.ToolError(str(exc)) from exc
        target = base / slug
        if not target.exists():
            return []
        return sorted(
            str(p.relative_to(base)) for p in target.rglob("*") if p.is_file()
        )
    return sorted(str(p.relative_to(base)) for p in base.rglob("*") if p.is_file())


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def read_gtm_output(relative_path: str) -> str:
    """Read an existing GTM deliverable file from outputs/ by its relative path."""
    base = outputs_dir()
    try:
        target = resolve_confined_path(base, relative_path)
    except ValueError as exc:
        raise agents.ToolError(str(exc)) from exc
    if not target.is_file():
        raise agents.ToolError(f"Output file not found: {relative_path!r}")
    return target.read_text(encoding="utf-8", errors="replace")


@agents.tool(
    annotations=_WRITE_LOCAL,
    title="Save local GTM deliverable",
)
async def write_gtm_output(
    product_slug: str, filename: str, content: str
) -> dict[str, Any]:
    """Write a GTM deliverable (Markdown, HTML, JSON, YAML) to outputs/<product_slug>/<filename>."""
    try:
        slug = validate_slug(product_slug)
        base = outputs_dir()
        product_dir = base / slug
        target = resolve_confined_path(product_dir, filename)
    except ValueError as exc:
        raise agents.ToolError(str(exc)) from exc

    target.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode("utf-8")
    target.write_bytes(data)
    return {
        "path": str(target.relative_to(base)),
        "absolute_path": str(target),
        "bytes_written": len(data),
    }
