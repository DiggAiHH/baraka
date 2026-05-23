from __future__ import annotations
from pathlib import Path
from cli.commands import focus


def test_missing_server_script_errors(tmp_repo: Path) -> None:
    (tmp_repo / "scripts" / "focus-server.py").unlink()
    assert focus.run(tmp_repo, task=None) == 1


def test_happy_path_spawns_subprocess(tmp_repo: Path, monkeypatch) -> None:
    calls = []
    def fake_popen(cmd, **kw):
        calls.append(cmd)
        class Fake:
            pid = 1234
        return Fake()
    import subprocess
    monkeypatch.setattr(subprocess, "Popen", fake_popen)
    rc = focus.run(tmp_repo, task=None)
    assert rc == 0
    assert len(calls) == 1
    assert "--port" in calls[0]
    assert "7842" in calls[0]


def test_with_task_passes_task_flag(tmp_repo: Path, monkeypatch) -> None:
    calls = []
    import subprocess
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **k: calls.append(cmd) or type("F", (), {"pid": 1})())
    focus.run(tmp_repo, task="T-005")
    assert "--task" in calls[0] and "T-005" in calls[0]
