from __future__ import annotations
from pathlib import Path
from cli.commands import modulbuch


def test_valid_kebab_slug(tmp_repo: Path) -> None:
    assert modulbuch.run(tmp_repo, slug="k7-heckenschere") == 0


def test_invalid_slug_rejected(tmp_repo: Path) -> None:
    assert modulbuch.run(tmp_repo, slug="K7 Heckenschere") == 1
    assert modulbuch.run(tmp_repo, slug="-leading") == 1
    assert modulbuch.run(tmp_repo, slug="trailing-") == 1
    assert modulbuch.run(tmp_repo, slug="UPPER") == 1


def test_missing_script_errors(tmp_repo: Path) -> None:
    (tmp_repo / "scripts" / "new-modulbuch.py").unlink()
    assert modulbuch.run(tmp_repo, slug="valid-slug") == 1
