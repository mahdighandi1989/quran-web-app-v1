"""A bot that answers 5xx leaves its security guards UNMEASURED, not «open» (2026-12-24)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "supervisor"))
import prod_check  # noqa: E402


def _run(monkeypatch, tmp_path, capsys, guard_status):
    def http(url, **kw):
        if url.startswith("https://site"):
            return 200, b'<script src="/assets/a.js">', {}
        return guard_status, b"", {}

    def no_client():
        raise prod_check.SupervisorError("down")
    monkeypatch.setattr(prod_check, "http", http)
    monkeypatch.setattr(prod_check, "frontend_url", lambda: "https://site")
    monkeypatch.setattr(prod_check, "service_url", lambda sid: "https://bot")
    monkeypatch.setattr(prod_check, "Client", no_client)
    monkeypatch.setattr(prod_check, "OUT", tmp_path / "out.json")
    monkeypatch.setattr(prod_check.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, "{}", ""))
    assert prod_check.main() == 1
    return json.loads(capsys.readouterr().out)["problems"]


def test_5xx_is_unmeasured(monkeypatch, tmp_path, capsys):
    whats = [p["what"] for p in _run(monkeypatch, tmp_path, capsys, 503)]
    assert sum("سنجیده نشد" in w for w in whats) == 2
    assert not any("پذیرفته شد" in w or "رد نکرد" in w for w in whats)


@pytest.mark.parametrize("text", ["پذیرفته شد", "رد نکرد"])
def test_an_accepted_call_is_still_p1(monkeypatch, tmp_path, capsys, text):
    assert any(p["p"] == "P1" and text in p["what"] for p in _run(monkeypatch, tmp_path, capsys, 200))
