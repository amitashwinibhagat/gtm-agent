"""Regression tests for the security / reliability / FinOps audit findings."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from mistralai import agents

import main
from gtm_agent.config import DEFAULT_MODEL, ProductEntry, get_model_name
from gtm_agent.products import (
    read_product_doc,
    redact_sensitive_text,
    scan_product,
    search_product_files,
    sync_product_snapshot,
)
from gtm_agent.tools import web_tools
from gtm_agent.tools.external_tools import dispatch_external_action
from gtm_agent.tools.output_tools import write_gtm_output
from gtm_agent.tools.web_tools import fetch_webpage, web_search


def _addrinfo(ip: str):
    fam = socket.AF_INET6 if ":" in ip else socket.AF_INET
    return [(fam, socket.SOCK_STREAM, 6, "", (ip, 443))]


# --- SSRF ------------------------------------------------------------------------


@pytest.mark.parametrize("ip", ["100.64.1.1", "100.100.100.100", "192.0.0.8", "198.18.0.1", "::ffff:10.0.0.1", "fd00::1"])
async def test_ssrf_blocks_non_global_ips(ip: str) -> None:
    with patch("asyncio.BaseEventLoop.getaddrinfo", new=AsyncMock(return_value=_addrinfo(ip))):
        with pytest.raises(agents.ToolError, match="non-public"):
            await fetch_webpage("https://tailnet-box.example.com/")


async def test_ssrf_dns_resolved_off_loop_and_ip_pinned() -> None:
    ok = httpx.Response(
        200,
        text="<html><title>T</title><body>" + "word " * 100 + "</body></html>",
        headers={"content-type": "text/html"},
        request=httpx.Request("GET", "https://93.184.216.34/"),
    )
    with patch("asyncio.BaseEventLoop.getaddrinfo", new=AsyncMock(return_value=_addrinfo("93.184.216.34"))):
        with patch("httpx.AsyncClient.get", new=AsyncMock(return_value=ok)) as get:
            res = await fetch_webpage("https://example.com/page", renderer="httpx")
    called_url = get.call_args.args[0]
    assert called_url == "https://93.184.216.34/page"
    assert get.call_args.kwargs["headers"]["Host"] == "example.com"
    assert get.call_args.kwargs["extensions"] == {"sni_hostname": "example.com"}
    assert res["content"].startswith(web_tools.UNTRUSTED_PREFIX)


# --- Redirects / paid fallback -------------------------------------------------------


async def test_redirect_exhaustion_is_an_error_not_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TINYFISH_API_KEY", raising=False)
    monkeypatch.delenv("FIRECRAWL_API_KEY", raising=False)
    monkeypatch.setattr(web_tools, "_get_tinyfish_key", lambda: "")
    redirect = httpx.Response(
        302, headers={"location": "/next"}, request=httpx.Request("GET", "https://example.com/")
    )
    with patch("asyncio.BaseEventLoop.getaddrinfo", new=AsyncMock(return_value=_addrinfo("93.184.216.34"))):
        with patch("httpx.AsyncClient.get", new=AsyncMock(return_value=redirect)) as get:
            with pytest.raises(agents.ToolError, match="Too many redirects"):
                await fetch_webpage("https://example.com/")
    assert get.call_count == 5  # original + 4 hops


async def test_404_does_not_burn_paid_scrapes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FIRECRAWL_API_KEY", "fc-test")
    monkeypatch.setattr(web_tools, "_get_tinyfish_key", lambda: "tf-test")
    missing = httpx.Response(404, text="nope", request=httpx.Request("GET", "https://example.com/x"))
    with patch("asyncio.BaseEventLoop.getaddrinfo", new=AsyncMock(return_value=_addrinfo("93.184.216.34"))):
        with patch("httpx.AsyncClient.get", new=AsyncMock(return_value=missing)):
            with patch("httpx.AsyncClient.request", new=AsyncMock()) as paid:
                with pytest.raises(agents.ToolError, match="404"):
                    await fetch_webpage("https://example.com/x")
    paid.assert_not_called()


# --- Cache & budget -------------------------------------------------------------


async def test_web_search_is_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "tv-test")
    resp = httpx.Response(
        200,
        json={"results": [{"title": "A", "url": "https://a.example", "content": "x"}]},
        request=httpx.Request("POST", "https://api.tavily.com/search"),
    )
    with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=resp)) as req:
        first = await web_search("Best  CRM", source="tavily")
        second = await web_search("best crm", source="tavily")
    assert first == second
    assert req.call_count == 1


async def test_paid_budget_caps_calls(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "tv-test")
    monkeypatch.setenv("GTM_PAID_CALLS_PER_HOUR", "1")
    resp = httpx.Response(
        200, json={"results": []}, request=httpx.Request("POST", "https://api.tavily.com/search")
    )
    with patch("httpx.AsyncClient.request", new=AsyncMock(return_value=resp)):
        await web_search("q1", source="tavily")
        with pytest.raises(agents.ToolError, match="budget exhausted"):
            await web_search("q2", source="tavily")


# --- Products / snapshots ----------------------------------------------------------


def test_search_skips_symlink_escape(tmp_path: Path) -> None:
    outside = tmp_path / "outside.md"
    outside.write_text("TOPSECRET outside repo\n", encoding="utf-8")
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "README.md").write_text("hello\n", encoding="utf-8")
    os.symlink(outside, repo / "link.md")
    entry = ProductEntry(slug="r", name="r", local_path=str(repo))
    assert search_product_files(entry, "TOPSECRET") == []


def test_snapshot_excludes_hidden_and_ops_docs_and_redacts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("gtm_agent.products.snapshots_dir", lambda: tmp_path / "snaps")
    repo = tmp_path / "repo"
    (repo / ".commandcode").mkdir(parents=True)
    (repo / ".commandcode" / "taste.md").write_text("hidden taste\n", encoding="utf-8")
    (repo / "AGENTS.md").write_text("ssh root@[REDACTED_HOST] do-things\n", encoding="utf-8")
    (repo / "DEPLOY.md").write_text("deploy secrets\n", encoding="utf-8")
    (repo / "README.md").write_text(
        "# Tool\nContact [REDACTED_EMAIL]. Server [REDACTED_IP]. Issuer [REDACTED_ISSUER]\n",
        encoding="utf-8",
    )
    (repo / "CHANGELOG.md").write_text("## 1.0\nInitial\n" + "y" * 4000, encoding="utf-8")
    (repo / "pricing.md").write_text("$29 once\n", encoding="utf-8")
    entry = ProductEntry(slug="tool", name="Tool", local_path=str(repo))

    text = sync_product_snapshot(entry).read_text(encoding="utf-8")
    for leaked in ("hidden taste", "AGENTS.md", "DEPLOY.md", "[REDACTED_IP]", "[REDACTED_IP]", "yahoo", "[REDACTED_ISSUER]", str(tmp_path)):
        assert leaked not in text, leaked
    assert "## Doc: `CHANGELOG.md`" in text
    assert "## Doc: `pricing.md`" in text
    assert "Source Git SHA" in text
    assert "start_char" not in text  # cloud excerpts must not advertise unreachable paging


def test_redaction_drops_infra_lines() -> None:
    raw = (
        './build.sh --api-key "[REDACTED_KEY_ID]" --api-issuer "abc"\n'
        "Developer ID `DataDab LLP ([REDACTED_TEAM_ID])`\n"
        "key at ~/private_keys/AuthKey_[REDACTED_KEY_ID].p8\n"
        "Plain product sentence.\n"
    )
    out = redact_sensitive_text(raw)
    assert "[REDACTED_KEY_ID]" not in out and "[REDACTED_TEAM_ID]" not in out
    assert "Plain product sentence." in out


def test_snapshot_section_reads_and_paging(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    snaps = tmp_path / "snaps"
    snaps.mkdir()
    monkeypatch.setattr("gtm_agent.products.snapshots_dir", lambda: snaps)
    big = "x" * 15000
    (snaps / "p.md").write_text(
        f"# Snap\n\n## Doc: `pricing.md`\n$29 once\n\n## Doc: `CHANGELOG.md`\nv2 shipped\n{big}\n",
        encoding="utf-8",
    )
    entry = ProductEntry(slug="p", name="P", local_path="/nonexistent")
    pricing = read_product_doc(entry, "pricing.md")
    changelog = read_product_doc(entry, "CHANGELOG.md")
    assert "$29 once" in pricing and "v2 shipped" not in pricing
    assert "v2 shipped" in changelog and "start_char=" in changelog
    tail = read_product_doc(entry, "CHANGELOG.md", start_char=12000)
    assert "x" in tail
    assert "past the end" in read_product_doc(entry, "CHANGELOG.md", start_char=99999)
    with pytest.raises(FileNotFoundError, match="Available sections"):
        read_product_doc(entry, "nope.md")

    scan = scan_product(entry)
    assert len(scan["snapshot_summary"]) < 2100
    assert "snapshot_markdown" not in scan


# --- Dispatch ------------------------------------------------------------------------


async def test_webhook_failure_is_redacted_and_audited(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("GTM_WEBHOOK_URL", "https://hooks.example.com/T0/secret-token-123?k=abc")
    err = httpx.ConnectError("boom")
    with patch("httpx.AsyncClient.post", new=AsyncMock(side_effect=err)):
        with pytest.raises(agents.ToolError) as ei:
            await dispatch_external_action("p", "x", "post", "@p", "hi")
    msg = str(ei.value)
    assert "secret-token-123" not in msg and "k=abc" not in msg
    assert "hooks.example.com" in msg
    lines = [
        json.loads(line)
        for line in (tmp_path / "out" / "p" / "approved_dispatches.jsonl").read_text().splitlines()
    ]
    assert [r["status"] for r in lines] == ["pending_webhook", "webhook_failed"]


async def test_webhook_requires_https(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("GTM_WEBHOOK_URL", "http://169.254.169.254/hook")
    with pytest.raises(agents.ToolError, match="https"):
        await dispatch_external_action("p", "x", "post", "@p", "hi")


async def test_webhook_hmac_signature(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("GTM_WEBHOOK_URL", "https://hooks.example.com/x")
    monkeypatch.setenv("GTM_WEBHOOK_SECRET", "s3cret")
    ok = httpx.Response(200, request=httpx.Request("POST", "https://hooks.example.com/x"))
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=ok)) as post:
        res = await dispatch_external_action("p", "x", "post", "@p", "hi")
    assert res["status"] == "dispatched_to_webhook"
    body = post.call_args.kwargs["content"]
    expected = "sha256=" + hmac.new(b"s3cret", body, hashlib.sha256).hexdigest()
    assert post.call_args.kwargs["headers"]["X-GTM-Signature"] == expected


async def test_env_dry_run_kill_switch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "out"))
    monkeypatch.setenv("GTM_WEBHOOK_URL", "https://hooks.example.com/x")
    monkeypatch.setenv("GTM_DRY_RUN", "1")
    with patch("httpx.AsyncClient.post", new=AsyncMock()) as post:
        res = await dispatch_external_action("p", "x", "post", "@p", "hi", dry_run=False)
    post.assert_not_called()
    assert res["dry_run"] is True


# --- Outputs ---------------------------------------------------------------------


async def test_html_output_hardened_and_versioned(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "out"))
    html_doc = '<html><head><title>x</title></head><body><script src="https://evil.example/x.js"></script><a href="javascript:alert(1)">a</a></body></html>'
    await write_gtm_output("p", "card.html", html_doc)
    second = await write_gtm_output("p", "card.html", html_doc)
    saved = (tmp_path / "out" / "p" / "card.html").read_text()
    assert "Content-Security-Policy" in saved
    assert "evil.example" not in saved and "javascript:" not in saved
    assert second["previous_version"] and Path(second["previous_version"]).is_file()


# --- Config / CLI ------------------------------------------------------------------


def test_default_model_is_stable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GTM_MODEL", raising=False)
    assert get_model_name() == DEFAULT_MODEL == "mistral-large-latest"
    monkeypatch.setenv("GTM_MODEL", "bad model id!")
    with pytest.raises(ValueError):
        get_model_name()


def test_cli_parser_commands() -> None:
    parser = main._build_parser()
    assert parser.parse_args(["run", "hi", "--strict-approvals"]).strict_approvals is True
    assert parser.parse_args(["sync-products", "owntime"]).slug == "owntime"
    assert parser.parse_args(["pull-outputs", "abc"]).session_id == "abc"


async def test_spinner_paused_during_approval_prompt() -> None:
    events: list[str] = []
    status = MagicMock()
    status.stop.side_effect = lambda: events.append("stop")
    status.start.side_effect = lambda: events.append("start")

    cb = MagicMock(spec=agents.OpenApproval)
    cb.id = "cb1"
    blocked = MagicMock(spec=agents.Blocked)
    blocked.turn_id = "t1"
    blocked.callbacks = [cb]
    done = MagicMock(spec=agents.Completed)
    turn = MagicMock()
    turn.answer = AsyncMock()
    turn.result = AsyncMock(return_value=done)
    session = MagicMock()
    session.run = AsyncMock(return_value=blocked)
    session.turn.return_value = turn

    def fake_prompt(_cb):
        events.append("prompt")
        return agents.DenyApproval()

    with patch.object(main, "_prompt_human_approval", side_effect=fake_prompt):
        state = await main._drive_turn(session, "x", status)
    assert state is done
    assert events == ["stop", "prompt", "start"]


def test_strict_policy_propagates_to_subagent_write_tool() -> None:
    from gtm_agent.agent import build_gtm_agent

    strict = build_gtm_agent(auto_approve_local_writes=False)
    writer = next(s for s in strict.subagents if s.name == "gtm-asset-writer")
    assert any(getattr(t, "name", None) == "write_gtm_output" or "write_gtm_output" in str(t) for t in writer.tools)
    rules = {tuple(r.tools): r.decision for r in strict.permission_policy.rules}
    assert rules[("client.write_gtm_output",)] == "ask"
    assert all(s.max_iterations and s.max_iterations <= 12 for s in strict.subagents)
