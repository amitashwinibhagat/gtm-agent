"""Approval policies for the GTM agent and its subagent tree."""

from __future__ import annotations

from mistralai import agents


def make_gtm_approval_policy(
    *, auto_approve_local_writes: bool = True
) -> agents.ApprovalHandler:
    """Create an approval handler covering the root agent and all subagents.

    - Always allows spawning subagents (`agents.spawn`).
    - Always allows tools marked `read_only_hint=True`.
    - Allows local deliverable writes (`client.write_gtm_output`) when
      `auto_approve_local_writes=True`.
    - Leaves external actions (`client.dispatch_external_action`) and any other
      non-read-only tools open (`KeepCallbackOpen()`) for explicit human review.
    """

    def _policy(
        ctx: agents.ApprovalCallbackContext, request: agents.ApprovalRequest
    ) -> agents.AllowApproval | agents.KeepCallbackOpen:
        tool_id = request.tool.id
        if tool_id == "agents.spawn":
            return agents.AllowApproval()
        if request.tool.annotations.read_only_hint is True:
            return agents.AllowApproval()
        if auto_approve_local_writes and tool_id == "client.write_gtm_output":
            return agents.AllowApproval()
        return agents.KeepCallbackOpen()

    return _policy


gtm_approval_policy = make_gtm_approval_policy(auto_approve_local_writes=True)
