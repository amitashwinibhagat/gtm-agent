"""ScriptedModel tests for the GTM orchestrator, subagents, and server-side PermissionPolicy."""

from __future__ import annotations

from pathlib import Path

import pytest
from mistralai import agents

import main
from gtm_agent.agent import build_gtm_agent


def test_agent_configuration() -> None:
    assert main.agent.name == "gtm-orchestrator"
    assert main.agent.permission_mode == "auto"
    assert main.agent.permission_policy is not None
    assert main.agent.permission_policy.default == "ask"
    assert {c.connector_name for c in main.agent._resolve_harness(None).connectors} >= {"notion", "google_drive_mcp"}
    import fnmatch
    rules = main.agent.permission_policy.rules
    for tool_id in ("connector_notion.create_page", "connector_google_drive_mcp.create_file", "tools.connector_google_drive_mcp.create_file"):
        rule = next(r for r in rules if any(fnmatch.fnmatchcase(tool_id, pattern) for pattern in r.tools))
        assert rule.decision == "allow"
    dispatch = next(r for r in rules if "client.dispatch_external_action" in r.tools)
    assert dispatch.decision == "ask"
    subagent_names = {s.name for s in main.agent.subagents}
    assert subagent_names == {
        "product-analyst",
        "market-icp-researcher",
        "community-growth-strategist",
        "gtm-asset-writer",
    }


async def test_read_only_tool_auto_approved_by_server_policy() -> None:
    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript("return await tools.client.list_products({})"),
            agents.testing.reply("Found registered products."),
        ]
    )
    state = await main.agent.override(model=model).run("List products")
    assert isinstance(state, agents.Completed)
    assert "Found registered products." in state.text
    model.assert_consumed()


async def test_external_dispatch_blocks_until_human_allows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "outputs"))
    monkeypatch.delenv("GTM_WEBHOOK_URL", raising=False)

    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript(
                'return await tools.client.dispatch_external_action({'
                'product_slug: "owntime", '
                'channel: "x", '
                'action_type: "post", '
                'target: "@owntime", '
                'payload_markdown: "Launched", '
                'dry_run: true'
                "})"
            ),
            agents.testing.reply("Dispatched after approval."),
        ]
    )
    session = await main.agent.override(model=model).start_session()
    try:
        state = await session.run("Post launch update")
        assert isinstance(state, agents.Blocked)
        assert len(state.callbacks) == 1
        cb = state.callbacks[0]
        assert isinstance(cb, agents.OpenApproval)
        assert cb.request.tool.id == "client.dispatch_external_action"

        turn = session.turn(state.turn_id)
        await turn.answer(cb.id, agents.AllowApproval())
        final_state = await turn.result(after=state)
        assert isinstance(final_state, agents.Completed)
        assert "Dispatched" in final_state.text
        model.assert_consumed()

        audit = tmp_path / "outputs" / "owntime" / "approved_dispatches.jsonl"
        assert audit.is_file()
    finally:
        await session.cancel()


async def test_external_dispatch_denied_does_not_write_audit_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "outputs"))

    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript(
                'return await tools.client.dispatch_external_action({'
                'product_slug: "owntime", '
                'channel: "reddit", '
                'action_type: "post", '
                'target: "r/macapps", '
                'payload_markdown: "Test post", '
                'dry_run: true'
                "})"
            ),
            agents.testing.reply("Action was denied by user."),
        ]
    )
    session = await main.agent.override(model=model).start_session()
    try:
        state = await session.run("Post to Reddit")
        assert isinstance(state, agents.Blocked)
        cb = state.callbacks[0]
        turn = session.turn(state.turn_id)
        await turn.answer(cb.id, agents.DenyApproval())
        final_state = await turn.result(after=state)
        assert isinstance(final_state, agents.Completed)
        model.assert_consumed()

        audit = tmp_path / "outputs" / "owntime" / "approved_dispatches.jsonl"
        assert not audit.exists()
    finally:
        await session.cancel()


async def test_strict_approvals_blocks_local_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GTM_OUTPUT_DIR", str(tmp_path / "outputs"))

    strict_agent = build_gtm_agent(auto_approve_local_writes=False)
    from gtm_agent.tools import (
        dispatch_external_action,
        list_gtm_outputs,
        list_products,
        read_gtm_output,
        write_gtm_output,
    )

    strict_with_write = agents.Agent(
        model="mistral-large-4",
        name="strict-test",
        tools=[
            list_products,
            list_gtm_outputs,
            read_gtm_output,
            dispatch_external_action,
            write_gtm_output,
        ],
        subagents=strict_agent.subagents,
        permission_mode=strict_agent.permission_mode,
        permission_policy=strict_agent.permission_policy,
    )
    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript(
                'return await tools.client.write_gtm_output({'
                'product_slug: "owntime", '
                'filename: "test.md", '
                'content: "hello"'
                "})"
            ),
            agents.testing.reply("Saved."),
        ]
    )
    session = await strict_with_write.override(model=model).start_session()
    try:
        state = await session.run("Write file")
        assert isinstance(state, agents.Blocked)
        cb = state.callbacks[0]
        assert isinstance(cb, agents.OpenApproval)
        assert cb.request.tool.id == "client.write_gtm_output"

        turn = session.turn(state.turn_id)
        await turn.answer(cb.id, agents.AllowApproval())
        final_state = await turn.result(after=state)
        assert isinstance(final_state, agents.Completed)
        model.assert_consumed()
    finally:
        await session.cancel()
