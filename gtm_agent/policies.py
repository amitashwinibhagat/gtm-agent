"""Server-side permission policies for the GTM agent and its subagent tree."""

from __future__ import annotations

from mistralai import agents


def build_gtm_permission_policy(
    *, auto_approve_local_writes: bool = True
) -> agents.PermissionPolicy:
    """Create a built-in server-side PermissionPolicy for both Vibe Code Web and CLI runs.

    - Allows `agents.spawn` and all read-only product, web, and output tools.
    - Allows `client.write_gtm_output` when `auto_approve_local_writes=True`
      (or asks when `False`, e.g. `--strict-approvals`).
    - Always asks (`decision="ask"`) for `client.dispatch_external_action` and
      defaults to `"ask"` for any unknown/future tool.
    """
    return agents.PermissionPolicy(
        default="ask",
        rules=[
            agents.PermissionRule(
                tools=[
                    "agents.spawn",
                    "client.list_products",
                    "client.scan_product_repo",
                    "client.read_product_file",
                    "client.search_product_codebase",
                    "client.web_search",
                    "client.fetch_webpage",
                    "client.list_gtm_outputs",
                    "client.read_gtm_output",
                ],
                decision="allow",
            ),
            agents.PermissionRule(
                tools=["client.write_gtm_output"],
                decision="allow" if auto_approve_local_writes else "ask",
            ),
            agents.PermissionRule(
                tools=["client.dispatch_external_action"],
                decision="ask",
            ),
        ],
    )


gtm_permission_policy = build_gtm_permission_policy(auto_approve_local_writes=True)

