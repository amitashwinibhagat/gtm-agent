from __future__ import annotations

import pytest

from gtm_agent.tools import web_tools


@pytest.fixture(autouse=True)
def _reset_web_state(monkeypatch: pytest.MonkeyPatch):
    web_tools._CACHE.clear()
    web_tools.PAID_BUDGET.reset()
    monkeypatch.delenv("GTM_DRY_RUN", raising=False)
    monkeypatch.delenv("GTM_WEBHOOK_SECRET", raising=False)
    yield
    web_tools._CACHE.clear()
    web_tools.PAID_BUDGET.reset()
