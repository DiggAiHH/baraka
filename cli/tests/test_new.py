from __future__ import annotations
from pathlib import Path
import pytest
from cli.commands import new


def test_creates_T002_after_T001(tmp_repo: Path) -> None:
    rc = new.run(tmp_repo, title="K7 Heckenschere", priority="P2")
    assert rc == 0
    target = tmp_repo / ".planning" / "T-002.md"
    assert target.exists()
    text = target.read_text(encoding="utf-8")
    assert "id: T-002" in text
    assert "title: K7 Heckenschere" in text
    assert "priority: P2" in text
    assert "## Vorbereitung" in text
    assert "## Ausfuehrung" in text
    assert "## Nacharbeit" in text


def test_minting_twice_yields_T002_then_T003(tmp_repo: Path) -> None:
    assert new.run(tmp_repo, title="erste", priority="P3") == 0
    assert new.run(tmp_repo, title="zweite", priority="P3") == 0
    assert (tmp_repo / ".planning" / "T-002.md").exists()
    assert (tmp_repo / ".planning" / "T-003.md").exists()


def test_collision_returns_error(tmp_repo: Path, monkeypatch) -> None:
    # Force next_task_id to return T-001 (collides with fixture)
    from cli.commands import new as new_mod
    monkeypatch.setattr(new_mod, "next_task_id", lambda r: "T-001")
    rc = new.run(tmp_repo, title="dup", priority="P3")
    assert rc == 1  # EXIT_USER_ERROR
