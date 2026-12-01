"""Tests for GTM output tools, SSRF protection, and external dispatch audit logging."""

from __future__ import annotations

import json
from pathlib import Path

from unittest.mock import AsyncMock, patch

import httpx
import pytest
from mistralai import agents

from gtm_agent.tools.external_tools import dispatch_external_action
from gtm_agent.tools.output_tools import (
    list_gtm_outputs,
    read_gtm_output,
    write_gtm_output,
)
from gtm_agent.tools.web_tools import fetch_webpage, web_search


async def test_output_tools_and_traversal_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "outputs"))

    res = await write_gtm_output("sample-saas", "icp/brief.md", "# ICP Brief\nTarget: CTOs\n")
    assert res["path"] == "sample-saas/icp/brief.md"
    assert res["bytes_written"] > 0

    files = await list_gtm_outputs("sample-saas")
    assert files == ["sample-saas/icp/brief.md"]

    content = await read_gtm_output("sample-saas/icp/brief.md")
    assert "Target: CTOs" in content

    with pytest.raises(agents.ToolError):
        await write_gtm_output("sample-saas", "../../escape.txt", "bad")

    with pytest.raises(agents.ToolError):
        await read_gtm_output("../secret.txt")


@pytest.mark.parametrize(
    "bad_url",
    [
        "file:///etc/passwd",
        "http://127.0.0.1:8080/admin",
        "http://localhost/health",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.1/internal",
    ],
)
async def test_fetch_webpage_blocks_ssrf(bad_url: str) -> None:
    with pytest.raises(agents.ToolError):
        await fetch_webpage(bad_url)


async def test_dispatch_external_action_writes_audit_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "outputs"))
    monkeypatch.delenv("GTM_WEBHOOK_URL", raising=False)

    res = await dispatch_external_action(
        product_slug="sample-saas",
        channel="reddit",
        action_type="reply",
        target="r/SaaS",
        payload_markdown="Happy to share how we handle release notes at PulseBoard.",
        dry_run=True,
    )
    assert res["status"] == "queued_for_manual_post"
    audit_file = Path(res["audit_file"])
    assert audit_file.is_file()
    record = json.loads(audit_file.read_text(encoding="utf-8").strip())
    assert record["channel"] == "reddit"
    assert record["target"] == "r/SaaS"
    assert record["dry_run"] is True


async def test_web_search_tinyfish_and_firecrawl_routing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TINYFISH_API_KEY", "tf-test")
    monkeypatch.setenv("FIRECRAWL_API_KEY", "fc-test")
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)

    tf_resp = httpx.Response(
        200,
        json={
            "query": "esim",
            "results": [
                {"title": "TF Result", "url": "https://example.org/esim", "snippet": "Good eSIM"}
            ],
        },
        request=httpx.Request("GET", "https://api.search.tinyfish.ai/"),
    )
    with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=tf_resp)):
        res_tf = await web_search("esim", max_results=2, source="tinyfish")
    assert len(res_tf) == 1
    assert res_tf[0]["source"] == "tinyfish"

    fc_resp = httpx.Response(
        200,
        json={
            "success": True,
            "data": [
                {"title": "Skip wrapper", "url": "https://www.google.com/goto?url=abc", "description": "skip"},
                {"title": "X Thread", "url": "https://x.com/user/status/1", "description": "Real thread"},
            ],
        },
        request=httpx.Request("POST", "https://api.firecrawl.dev/v1/search"),
    )
    with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=fc_resp)):
        res_fc = await web_search("site:x.com wispr flow", max_results=3, source="auto")
    assert len(res_fc) == 1
    assert res_fc[0]["url"] == "https://x.com/user/status/1"
    assert res_fc[0]["source"] == "firecrawl"


async def test_fetch_webpage_tinyfish_and_firecrawl_renderers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TINYFISH_API_KEY", "tf-test")
    monkeypatch.setenv("FIRECRAWL_API_KEY", "fc-test")

    tf_fetch = httpx.Response(
        200,
        json={
            "results": [
                {
                    "final_url": "https://www.datadab.com",
                    "title": "DataDab",
                    "text": "# DataDab\nB2B SaaS positioning.",
                }
            ]
        },
        request=httpx.Request("POST", "https://api.fetch.tinyfish.ai/"),
    )
    fc_fetch = httpx.Response(
        200,
        json={
            "success": True,
            "data": {
                "markdown": "# DataDab\nRendered by Firecrawl.",
                "metadata": {"title": "DataDab FC", "sourceURL": "https://www.datadab.com"},
            },
        },
        request=httpx.Request("POST", "https://api.firecrawl.dev/v1/scrape"),
    )

    with patch(
        "gtm_agent.tools.web_tools._resolve_public_ip",
        new=AsyncMock(return_value=("https://www.datadab.com", "www.datadab.com", "93.184.216.34")),
    ):
        with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=tf_fetch)):
            res_tf = await fetch_webpage("https://www.datadab.com", renderer="tinyfish")
        assert res_tf["renderer"] == "tinyfish"
        assert "DataDab" in res_tf["content"]

        with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=fc_fetch)):
            res_fc = await fetch_webpage("https://www.datadab.com", renderer="firecrawl")
        assert res_fc["renderer"] == "firecrawl"
        assert res_fc["title"] == "DataDab FC"
