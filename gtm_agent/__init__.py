"""Multi-agent Go-To-Market (GTM) system powered by Mistral Managed Agents."""

from gtm_agent.agent import build_gtm_agent
from gtm_agent.policies import gtm_approval_policy, make_gtm_approval_policy

__all__ = [
    "build_gtm_agent",
    "gtm_approval_policy",
    "make_gtm_approval_policy",
]
