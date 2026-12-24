"""A suspended Render service fails at once; a cold start is still retried (2026-12-24)."""
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "supervisor"))
import client  # noqa: E402


def _client(monkeypatch, responses):
    monkeypatch.setenv("QS_API_BASE", "https://bot.example")
    monkeypatch.setenv("SUPERVISOR_PASSWORD", "x")
    calls, sleeps = [], []
    monkeypatch.setattr(client, "http", lambda url, **kw: calls.append(url) or responses[len(calls) - 1])
    monkeypatch.setattr(time, "sleep", sleeps.append)
    return client.Client(), calls, sleeps


@pytest.mark.parametrize("response", [
    (503, b"", {"x-render-routing": "suspend-by-user"}),
    (503, b"<title>Service Suspended</title>", {}),
])
def test_suspended_service_is_reported_without_waiting(monkeypatch, response):
    c, calls, sleeps = _client(monkeypatch, [response])
    with pytest.raises(client.SupervisorError, match="معلق"):
        c.login()
    assert len(calls) == 1 and sleeps == []


def test_cold_start_503_is_still_retried(monkeypatch):
    c, calls, sleeps = _client(monkeypatch, [(503, b"", {"x-render-routing": "no-server"}), (200, b'{"token":"t"}', {})])
    assert c.login() == "t"
    assert len(calls) == 2 and sleeps == [20]
