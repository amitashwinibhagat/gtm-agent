"""ScriptedModel tests for the GTM orchestrator, subagents, and human approval gates."""

from __future__ import annotations

from pathlib import Path

import pytest
from mistralai import agents

import main
from gtm_agent.policies import gtm_approval_policy


def test_agent_configuration() -> None:
    assert main.agent.name == "gtm-orchestrator"
    assert main.agent.permission_mode == "ask"
    subagent_names = {s.name for s in main.agent.subagents}
    assert subagent_names == {
        "product-analyst",
        "market-icp-researcher",
        "community-growth-strategist",
        "gtm-asset-writer",
    }


async def test_read_only_tool_auto_approved_with_scripted_model() -> None:
    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript("return await tools.client.list_products({})"),
            agents.testing.reply("Found sample-saas."),
        ]
    )
    state = await main.agent.override(model=model).run(
        "List products",
        on_approval=gtm_approval_policy,
    )
    assert isinstance(state, agents.Completed)
    assert "sample-saas" in state.text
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
                'product_slug: "sample-saas", '
                'channel: "x", '
                'action_type: "post", '
                'target: "@pulseboard", '
                'payload_markdown: "v0.9.0 is live", '
                'dry_run: true'
                "})"
            ),
            agents.testing.reply("Dispatched after approval."),
        ]
    )
    session = await main.agent.override(model=model).start_session(
        on_approval=gtm_approval_policy
    )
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

        audit = tmp_path / "outputs" / "sample-saas" / "approved_dispatches.jsonl"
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
                'product_slug: "sample-saas", '
                'channel: "reddit", '
                'action_type: "post", '
                'target: "r/SaaS", '
                'payload_markdown: "Test post", '
                'dry_run: true'
                "})"
            ),
            agents.testing.reply("Action was denied by user."),
        ]
    )
    session = await main.agent.override(model=model).start_session(
        on_approval=gtm_approval_policy
    )
    try:
        state = await session.run("Post to Reddit")
        assert isinstance(state, agents.Blocked)
        cb = state.callbacks[0]
        turn = session.turn(state.turn_id)
        await turn.answer(cb.id, agents.DenyApproval())
        final_state = await turn.result(after=state)
        assert isinstance(final_state, agents.Completed)
        model.assert_consumed()

        audit = tmp_path / "outputs" / "sample-saas" / "approved_dispatches.jsonl"
        assert not audit.exists()
    finally:
        await session.cancel()
