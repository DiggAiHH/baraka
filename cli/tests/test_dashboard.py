from __future__ import annotations
from pathlib import Path
from cli.commands import dashboard


def test_happy_path_writes_data_js(tmp_repo: Path) -> None:
    rc = dashboard.run(tmp_repo, no_open=True)
    assert rc == 0
    assert (tmp_repo / "dashboard" / "data.js").exists()


def test_no_open_skips_browser(tmp_repo: Path, monkeypatch) -> None:
    monkeypatch.delenv("BARAKA_NO_OPEN", raising=False)
    opened = []
    import webbrowser
    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: opened.append(a))
    dashboard.run(tmp_repo, no_open=True)
    assert opened == []


def test_missing_generate_script_errors(tmp_repo: Path) -> None:
    (tmp_repo / "dashboard" / "generate-dashboard.py").unlink()
    assert dashboard.run(tmp_repo, no_open=True) == 1
