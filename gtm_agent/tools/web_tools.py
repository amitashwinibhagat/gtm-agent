"""Live web search and SSRF-protected webpage reader tools."""

from __future__ import annotations

import html
import ipaddress
import os
import re
import socket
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


@agents.tool(annotations=_READ_ONLY_WEB)
async def web_search(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Search the public web for competitors, ICP discussions, Reddit/HN threads, and pricing."""
    q = query.strip()
    if not q:
        raise agents.ToolError("Search query cannot be empty.")
    limit = max(1, min(max_results, 10))

    tavily_key = os.environ.get("TAVILY_API_KEY", "").strip()
    brave_key = os.environ.get("BRAVE_API_KEY", "").strip()

    async with httpx.AsyncClient(
        timeout=15.0,
        headers={"User-Agent": _USER_AGENT},
        follow_redirects=True,
    ) as client:
        if tavily_key:
            try:
                resp = await client.post(
                    "https://api.tavily.com/search",
                    json={"api_key": tavily_key, "query": q, "max_results": limit},
                )
                resp.raise_for_status()
                data = resp.json()
                return [
                    {
                        "title": str(r.get("title", "")),
                        "url": str(r.get("url", "")),
                        "snippet": str(r.get("content", ""))[:500],
                    }
                    for r in (data.get("results") or [])[:limit]
                ]
            except httpx.HTTPError as exc:
                raise agents.ToolError(f"Tavily search failed: {exc}") from exc

        if brave_key:
            try:
                resp = await client.get(
                    "https://api.search.brave.com/res/v1/web/search",
                    params={"q": q, "count": limit},
                    headers={"X-Subscription-Token": brave_key, "Accept": "application/json"},
                )
                resp.raise_for_status()
                data = resp.json()
                web_results = (data.get("web") or {}).get("results") or []
                return [
                    {
                        "title": str(r.get("title", "")),
                        "url": str(r.get("url", "")),
                        "snippet": str(r.get("description", ""))[:500],
                    }
                    for r in web_results[:limit]
                ]
            except httpx.HTTPError as exc:
                raise agents.ToolError(f"Brave search failed: {exc}") from exc

        # DuckDuckGo HTML fallback (no API key required)
        try:
            resp = await client.post(
                "https://html.duckduckgo.com/html/",
                data={"q": q},
            )
            if resp.status_code in {403, 429}:
                raise agents.ToolError(
                    f"Web search rate-limited (HTTP {resp.status_code}). "
                    "Set TAVILY_API_KEY or BRAVE_API_KEY in .env for reliable search."
                )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise agents.ToolError(
                f"Web search request failed ({exc}). Check network or set TAVILY_API_KEY."
            ) from exc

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
                results.append({"title": title, "url": href, "snippet": snippet[:500]})
            if len(results) >= limit:
                break
        return results


@agents.tool(annotations=_READ_ONLY_WEB)
async def fetch_webpage(url: str, max_chars: int = 10000) -> dict[str, Any]:
    """Fetch a public HTTP(S) webpage and extract its title and clean readable text."""
    current_url = _validate_public_http_url(url)
    limit = max(500, min(max_chars, 30000))

    async with httpx.AsyncClient(
        timeout=15.0,
        headers={"User-Agent": _USER_AGENT},
        follow_redirects=False,
    ) as client:
        resp: httpx.Response | None = None
        for _ in range(4):
            try:
                resp = await client.get(current_url)
            except httpx.HTTPError as exc:
                raise agents.ToolError(
                    f"Failed to fetch {current_url}: {exc}"
                ) from exc

            if resp.status_code in {301, 302, 303, 307, 308}:
                loc = resp.headers.get("location")
                if not loc:
                    break
                next_url = urljoin(current_url, loc)
                current_url = _validate_public_http_url(next_url)
                continue
            break

        if resp is None:
            raise agents.ToolError(f"No response received for {url}")
        if resp.status_code >= 400:
            raise agents.ToolError(
                f"Webpage returned HTTP {resp.status_code} for {current_url}"
            )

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

        truncated = len(body_text) > limit
        return {
            "url": current_url,
            "title": title,
            "content": body_text[:limit],
            "truncated": truncated,
        }
