from __future__ import annotations
from pathlib import Path
from cli.commands import maintenance


def test_default_lookahead_from_config(tmp_repo: Path) -> None:
    assert maintenance.run(tmp_repo, lookahead=None) == 0


def test_explicit_lookahead(tmp_repo: Path) -> None:
    assert maintenance.run(tmp_repo, lookahead=7) == 0


def test_missing_script_errors(tmp_repo: Path) -> None:
    (tmp_repo / "scripts" / "maintenance-check.py").unlink()
    assert maintenance.run(tmp_repo, lookahead=None) == 1
