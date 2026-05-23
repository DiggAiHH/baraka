from __future__ import annotations
from pathlib import Path
from cli.commands import shop


def test_happy_path_calls_geo_shopping(tmp_repo: Path) -> None:
    assert shop.run(tmp_repo, query=None) == 0


def test_with_query(tmp_repo: Path) -> None:
    assert shop.run(tmp_repo, query="Schrauben M6") == 0


def test_missing_script_errors(tmp_repo: Path) -> None:
    (tmp_repo / "scripts" / "geo-shopping.py").unlink()
    assert shop.run(tmp_repo, query=None) == 1
