"""Tools for inspecting registered local software product codebases and snapshots."""

from __future__ import annotations

from typing import Any

from mistralai import agents

from gtm_agent.config import get_product_by_slug, load_products
from gtm_agent.products import (
    product_availability,
    read_product_doc,
    scan_product,
    search_product_files,
)

_READ_ONLY_LOCAL = agents.ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)


def _require_product(product_slug: str):
    entry = get_product_by_slug(product_slug)
    if entry is None:
        available = [p.slug for p in load_products()]
        raise agents.ToolError(
            f"Unknown product slug {product_slug!r}. Available slugs: {available}"
        )
    return entry


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def list_products() -> list[dict[str, Any]]:
    """List all registered software products, their slugs, taglines, stages, and availability."""
    entries = load_products()
    return [
        {
            "slug": e.slug,
            "name": e.name,
            "tagline": e.tagline,
            "stage": e.stage,
            "url": e.url,
            "availability": product_availability(e),
            "local_path": e.local_path,
        }
        for e in entries
    ]


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def scan_product_repo(product_slug: str) -> dict[str, Any]:
    """Scan a product's local codebase (or synced snapshot) for stack, docs, manifests, and recent commits."""
    entry = _require_product(product_slug)
    return scan_product(entry)


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def read_product_file(product_slug: str, relative_path: str) -> str:
    """Read a documentation, changelog, pricing, or source file from a registered product repository."""
    entry = _require_product(product_slug)
    try:
        return read_product_doc(entry, relative_path)
    except (ValueError, FileNotFoundError) as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def search_product_codebase(
    product_slug: str, query: str, max_matches: int = 20
) -> list[dict[str, Any]]:
    """Search a product's codebase and docs for a keyword or phrase (case-insensitive)."""
    entry = _require_product(product_slug)
    bounded = max(1, min(max_matches, 50))
    try:
        return search_product_files(entry, query, max_matches=bounded)
    except (ValueError, FileNotFoundError) as exc:
        raise agents.ToolError(str(exc)) from exc
