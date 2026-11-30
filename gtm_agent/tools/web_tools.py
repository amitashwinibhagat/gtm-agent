"""Live web search and SSRF-protected webpage reader tools (Tavily, TinyFish, Firecrawl, Brave, DDG)."""

from __future__ import annotations

import html
import ipaddress
import json
import os
import re
import socket
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from mistralai import agents

_READ_ONLY_WEB = agents.ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=True,
)

_USER_AGENT = "GTM-Agent/0.1 (+https://docs.mistral.ai/studio/agents)"


def _validate_public_http_url(url: str) -> str:
    """Ensure URL is http(s) and resolves only to public, non-reserved IP addresses."""
    parsed = urlparse(url.strip())
    if parsed.scheme.lower() not in {"http", "https"}:
        raise agents.ToolError(
            f"Unsupported URL scheme {parsed.scheme!r}. Only http and https are allowed."
        )
    hostname = parsed.hostname
    if not hostname:
        raise agents.ToolError(f"URL is missing a hostname: {url!r}")
    if hostname.lower() in {"localhost", "localhost.localdomain"}:
        raise agents.ToolError(f"Blocked local hostname: {hostname!r}")

    port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    try:
        addr_info = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise agents.ToolError(f"Could not resolve hostname {hostname!r}: {exc}") from exc

    if not addr_info:
        raise agents.ToolError(f"No IP addresses resolved for {hostname!r}")

    for _, _, _, _, sockaddr in addr_info:
        ip_str = sockaddr[0]
        ip_obj = ipaddress.ip_address(ip_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise agents.ToolError(
                f"Blocked non-public IP address ({ip_str}) for hostname {hostname!r}."
            )

    return url.strip()


def _extract_ddg_url(href: str) -> str:
    if "uddg=" in href:
        qs = parse_qs(urlparse(href).query)
        if "uddg" in qs and qs["uddg"]:
            return unquote(qs["uddg"][0])
    if href.startswith("//"):
        return "https:" + href
    return href


def _get_tinyfish_key() -> str:
    key = os.environ.get("TINYFISH_API_KEY", "").strip()
    if key:
        return key
    cfg = Path.home() / ".tinyfish" / "config.json"
    if cfg.is_file():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
            return str(data.get("apiKey") or data.get("api_key") or "").strip()
        except (OSError, json.JSONDecodeError):
            return ""
    return ""


async def _search_tavily(
    client: httpx.AsyncClient, q: str, limit: int, api_key: str
) -> list[dict[str, str]]:
    resp = await client.post(
        "https://api.tavily.com/search",
        json={"api_key": api_key, "query": q, "max_results": limit},
    )
    resp.raise_for_status()
    data = resp.json()
    return [
        {
            "title": str(r.get("title", "")),
            "url": str(r.get("url", "")),
            "snippet": str(r.get("content", ""))[:500],
            "source": "tavily",
        }
        for r in (data.get("results") or [])[:limit]
    ]


async def _search_tinyfish(
    client: httpx.AsyncClient, q: str, limit: int, api_key: str
) -> list[dict[str, str]]:
    resp = await client.get(
        "https://api.search.tinyfish.ai/",
        params={"query": q},
        headers={"X-API-Key": api_key},
    )
    resp.raise_for_status()
    data = resp.json()
    return [
        {
            "title": str(r.get("title", "")),
            "url": str(r.get("url", "")),
            "snippet": str(r.get("snippet", ""))[:500],
            "source": "tinyfish",
        }
        for r in (data.get("results") or [])[:limit]
    ]


async def _search_firecrawl(
    client: httpx.AsyncClient, q: str, limit: int, api_key: str
) -> list[dict[str, str]]:
    resp = await client.post(
        "https://api.firecrawl.dev/v1/search",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"query": q, "limit": min(limit + 3, 10)},
    )
    resp.raise_for_status()
    data = resp.json()
    items: list[dict[str, str]] = []
    for r in data.get("data") or []:
        url = str(r.get("url", "")).strip()
        # Filter out opaque Google redirect wrappers sometimes returned by Firecrawl search
        if not url or "google.com/goto?" in url:
            continue
        items.append(
            {
                "title": str(r.get("title", "")),
                "url": url,
                "snippet": str(r.get("description") or r.get("markdown") or "")[:500],
                "source": "firecrawl",
            }
        )
        if len(items) >= limit:
            break
    return items


async def _search_brave(
    client: httpx.AsyncClient, q: str, limit: int, api_key: str
) -> list[dict[str, str]]:
    resp = await client.get(
        "https://api.search.brave.com/res/v1/web/search",
        params={"q": q, "count": limit},
        headers={"X-Subscription-Token": api_key, "Accept": "application/json"},
    )
    resp.raise_for_status()
    data = resp.json()
    web_results = (data.get("web") or {}).get("results") or []
    return [
        {
            "title": str(r.get("title", "")),
            "url": str(r.get("url", "")),
            "snippet": str(r.get("description", ""))[:500],
            "source": "brave",
        }
        for r in web_results[:limit]
    ]


async def _search_ddg(
    client: httpx.AsyncClient, q: str, limit: int
) -> list[dict[str, str]]:
    resp = await client.post("https://html.duckduckgo.com/html/", data={"q": q})
    if resp.status_code in {403, 429}:
        raise httpx.HTTPStatusError(
            f"DuckDuckGo rate-limited (HTTP {resp.status_code})",
            request=resp.request,
            response=resp,
        )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    results: list[dict[str, str]] = []
    for item in soup.select(".result"):
        a = item.select_one("a.result__a")
        if not a:
            continue
        title = a.get_text(" ", strip=True)
        href = _extract_ddg_url(str(a.get("href", "")))
        snip_el = item.select_one(".result__snippet")
        snippet = snip_el.get_text(" ", strip=True) if snip_el else ""
        if href:
            results.append(
                {"title": title, "url": href, "snippet": snippet[:500], "source": "duckduckgo"}
            )
        if len(results) >= limit:
            break
    return results


@agents.tool(annotations=_READ_ONLY_WEB)
async def web_search(
    query: str, max_results: int = 5, source: str = "auto"
) -> list[dict[str, str]]:
    """Search the public web for competitors, ICP discussions, Reddit/X/HN threads, and pricing.

    `source` can be `"auto"`, `"tavily"`, `"tinyfish"`, `"firecrawl"`, `"brave"`, or `"ddg"`.
    """
    q = query.strip()
    if not q:
        raise agents.ToolError("Search query cannot be empty.")
    limit = max(1, min(max_results, 10))
    mode = (source or "auto").strip().lower()

    tavily_key = os.environ.get("TAVILY_API_KEY", "").strip()
    firecrawl_key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    tinyfish_key = _get_tinyfish_key()
    brave_key = os.environ.get("BRAVE_API_KEY", "").strip()

    is_x_query = "site:x.com" in q.lower() or "site:twitter.com" in q.lower()

    # Build ordered backend attempts
    attempts: list[tuple[str, str]] = []
    if mode != "auto":
        key_map = {
            "tavily": tavily_key,
            "tinyfish": tinyfish_key,
            "firecrawl": firecrawl_key,
            "brave": brave_key,
            "ddg": "ddg",
        }
        if mode not in key_map:
            raise agents.ToolError(
                f"Unknown search source {source!r}. Use auto, tavily, tinyfish, firecrawl, brave, or ddg."
            )
        if not key_map[mode]:
            raise agents.ToolError(f"Search source {mode!r} is not configured (missing API key).")
        attempts.append((mode, key_map[mode]))
    else:
        if is_x_query and firecrawl_key:
            attempts.append(("firecrawl", firecrawl_key))
        if tavily_key:
            attempts.append(("tavily", tavily_key))
        if tinyfish_key:
            attempts.append(("tinyfish", tinyfish_key))
        if firecrawl_key and not is_x_query:
            attempts.append(("firecrawl", firecrawl_key))
        if brave_key:
            attempts.append(("brave", brave_key))
        attempts.append(("ddg", "ddg"))

    errors: list[str] = []
    async with httpx.AsyncClient(
        timeout=20.0,
        headers={"User-Agent": _USER_AGENT},
        follow_redirects=True,
    ) as client:
        for backend, key in attempts:
            try:
                if backend == "tavily":
                    res = await _search_tavily(client, q, limit, key)
                elif backend == "tinyfish":
                    res = await _search_tinyfish(client, q, limit, key)
                elif backend == "firecrawl":
                    res = await _search_firecrawl(client, q, limit, key)
                elif backend == "brave":
                    res = await _search_brave(client, q, limit, key)
                else:
                    res = await _search_ddg(client, q, limit)
                if res or mode != "auto":
                    return res
            except httpx.HTTPError as exc:
                errors.append(f"{backend}: {exc}")
                continue

    if errors:
        raise agents.ToolError("All web search backends failed: " + "; ".join(errors))
    return []


async def _fetch_via_tinyfish(
    client: httpx.AsyncClient, url: str, limit: int, api_key: str
) -> dict[str, Any] | None:
    resp = await client.post(
        "https://api.fetch.tinyfish.ai/",
        headers={"X-API-Key": api_key},
        json={"urls": [url], "format": "markdown"},
    )
    resp.raise_for_status()
    results = resp.json().get("results") or []
    if not results:
        return None
    item = results[0]
    text = str(item.get("text") or "").strip()
    if not text:
        return None
    return {
        "url": str(item.get("final_url") or url),
        "title": str(item.get("title") or "").strip(),
        "content": text[:limit],
        "truncated": len(text) > limit,
        "renderer": "tinyfish",
    }


async def _fetch_via_firecrawl(
    client: httpx.AsyncClient, url: str, limit: int, api_key: str
) -> dict[str, Any] | None:
    resp = await client.post(
        "https://api.firecrawl.dev/v1/scrape",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"url": url, "formats": ["markdown"]},
    )
    resp.raise_for_status()
    body = resp.json()
    if not body.get("success"):
        return None
    data = body.get("data") or {}
    md = str(data.get("markdown") or "").strip()
    if not md:
        return None
    meta = data.get("metadata") or {}
    return {
        "url": str(meta.get("sourceURL") or url),
        "title": str(meta.get("title") or "").strip(),
        "content": md[:limit],
        "truncated": len(md) > limit,
        "renderer": "firecrawl",
    }


@agents.tool(annotations=_READ_ONLY_WEB)
async def fetch_webpage(
    url: str, max_chars: int = 10000, renderer: str = "auto"
) -> dict[str, Any]:
    """Fetch a public HTTP(S) webpage and extract its title and clean readable text.

    `renderer` can be `"auto"` (httpx first, auto-upgrading to TinyFish/Firecrawl for JS/blocked pages),
    `"httpx"`, `"tinyfish"`, or `"firecrawl"`.
    """
    current_url = _validate_public_http_url(url)
    limit = max(500, min(max_chars, 30000))
    mode = (renderer or "auto").strip().lower()

    tinyfish_key = _get_tinyfish_key()
    firecrawl_key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    is_reddit = "reddit.com" in urlparse(current_url).netloc.lower()

    async with httpx.AsyncClient(
        timeout=20.0,
        headers={"User-Agent": _USER_AGENT},
        follow_redirects=False,
    ) as client:
        if mode == "tinyfish":
            if not tinyfish_key:
                raise agents.ToolError("TINYFISH_API_KEY is not configured.")
            tf_res = await _fetch_via_tinyfish(client, current_url, limit, tinyfish_key)
            if tf_res:
                return tf_res
            raise agents.ToolError(f"TinyFish fetch returned empty content for {current_url}")

        if mode == "firecrawl":
            if not firecrawl_key:
                raise agents.ToolError("FIRECRAWL_API_KEY is not configured.")
            fc_res = await _fetch_via_firecrawl(client, current_url, limit, firecrawl_key)
            if fc_res:
                return fc_res
            raise agents.ToolError(f"Firecrawl scrape returned empty content for {current_url}")

        # Try fast direct httpx first
        httpx_error: str | None = None
        httpx_result: dict[str, Any] | None = None
        resp: httpx.Response | None = None
        for _ in range(4):
            try:
                resp = await client.get(current_url)
            except httpx.HTTPError as exc:
                httpx_error = f"Failed to fetch {current_url}: {exc}"
                resp = None
                break

            if resp.status_code in {301, 302, 303, 307, 308}:
                loc = resp.headers.get("location")
                if not loc:
                    break
                next_url = urljoin(current_url, loc)
                current_url = _validate_public_http_url(next_url)
                continue
            break

        if resp is not None and resp.status_code < 400:
            content_type = resp.headers.get("content-type", "").lower()
            raw_text = resp.text
            title = ""
            if "html" in content_type or "<html" in raw_text[:500].lower():
                soup = BeautifulSoup(raw_text, "html.parser")
                if soup.title and soup.title.string:
                    title = soup.title.string.strip()
                for tag in soup(["script", "style", "noscript", "svg"]):
                    tag.decompose()
                cleaned = html.unescape(soup.get_text("\n"))
                lines = [
                    re.sub(r"\s+", " ", line).strip()
                    for line in cleaned.splitlines()
                    if line.strip()
                ]
                body_text = "\n".join(lines)
            else:
                body_text = raw_text

            httpx_result = {
                "url": current_url,
                "title": title,
                "content": body_text[:limit],
                "truncated": len(body_text) > limit,
                "renderer": "httpx",
            }
            if mode == "httpx" or len(body_text) >= 250:
                return httpx_result
        elif resp is not None:
            httpx_error = f"Webpage returned HTTP {resp.status_code} for {current_url}"
        elif httpx_error is None:
            httpx_error = f"No response received for {url}"

        if mode == "httpx":
            raise agents.ToolError(httpx_error or f"Failed to fetch {url}")

        # Auto-upgrade to TinyFish Fetch, then Firecrawl Scrape (skip Firecrawl on Reddit)
        if tinyfish_key:
            try:
                tf_res = await _fetch_via_tinyfish(client, current_url, limit, tinyfish_key)
                if tf_res and len(tf_res["content"]) >= (
                    len(httpx_result["content"]) if httpx_result else 0
                ):
                    return tf_res
            except httpx.HTTPError:
                pass

        if firecrawl_key and not is_reddit:
            try:
                fc_res = await _fetch_via_firecrawl(client, current_url, limit, firecrawl_key)
                if fc_res and len(fc_res["content"]) >= (
                    len(httpx_result["content"]) if httpx_result else 0
                ):
                    return fc_res
            except httpx.HTTPError:
                pass

        if httpx_result is not None:
            return httpx_result
        raise agents.ToolError(httpx_error or f"Failed to fetch {current_url}")
