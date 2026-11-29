"""Tests for GTM output tools, SSRF protection, and external dispatch audit logging."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from mistralai import agents

from gtm_agent.tools.external_tools import dispatch_external_action
from gtm_agent.tools.output_tools import (
    list_gtm_outputs,
    read_gtm_output,
    write_gtm_output,
)
from gtm_agent.tools.web_tools import fetch_webpage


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
