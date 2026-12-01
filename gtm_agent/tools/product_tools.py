"""Tools for inspecting registered local software product codebases and snapshots."""

from __future__ import annotations

import asyncio
from typing import Any

from mistralai import agents

from gtm_agent.config import ProductEntry, get_product_by_slug, load_products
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


def _require_product(product_slug: str) -> ProductEntry:
    entry = get_product_by_slug(product_slug)
    if entry is None:
        available = [p.slug for p in load_products()]
        raise agents.ToolError(
            f"Unknown product slug {product_slug!r}. Available slugs: {available}"
        )
    return entry


def _list_products_sync() -> list[dict[str, Any]]:
    return [
        {
            "slug": e.slug,
            "name": e.name,
            "tagline": e.tagline,
            "stage": e.stage,
            "url": e.url,
            "availability": product_availability(e),
            "compliance_rules": e.compliance_rules,
        }
        for e in load_products()
    ]


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def list_products() -> list[dict[str, Any]]:
    """List registered software products, their slugs, taglines, stages, availability, and compliance rules."""
    return await asyncio.to_thread(_list_products_sync)


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def scan_product_repo(product_slug: str) -> dict[str, Any]:
    """Scan a product's local codebase (or a compact summary + section index of its synced snapshot)."""
    entry = await asyncio.to_thread(_require_product, product_slug)
    return await asyncio.to_thread(scan_product, entry)


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def read_product_file(
    product_slug: str, relative_path: str, start_char: int = 0
) -> str:
    """Read a doc, changelog, pricing, or source file from a product repo (or a named snapshot section).

    Long content is paged: pass `start_char` from the truncation notice to continue reading.
    """
    entry = await asyncio.to_thread(_require_product, product_slug)
    try:
        return await asyncio.to_thread(
            read_product_doc, entry, relative_path, 12000, max(0, start_char)
        )
    except (ValueError, FileNotFoundError) as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(annotations=_READ_ONLY_LOCAL)
async def search_product_codebase(
    product_slug: str, query: str, max_matches: int = 20
) -> list[dict[str, Any]]:
    """Search a product's codebase and docs for a keyword or phrase (case-insensitive)."""
    entry = await asyncio.to_thread(_require_product, product_slug)
    bounded = max(1, min(max_matches, 50))
    try:
        return await asyncio.to_thread(search_product_files, entry, query, bounded)
    except (ValueError, FileNotFoundError) as exc:
        raise agents.ToolError(str(exc)) from exc
