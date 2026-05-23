"""Lock the cli.core public contract - if anything here breaks, every command breaks."""

from __future__ import annotations

import shutil
from pathlib import Path

from cli.core import (
    Document, RepoNotFoundError, Task,
    discover_tasks, find_repo_root, next_task_id, parse_task,
    read_document, repo_paths, set_checkbox, toggle_checkbox,
    with_body, write_document, atomic_write_text,
)


def test_find_repo_root_walks_up(tmp_repo: Path) -> None:
    nested = tmp_repo / "a" / "b" / "c"
    nested.mkdir(parents=True)
    found = find_repo_root(nested)
    assert found == tmp_repo


def test_find_repo_root_raises_when_missing(tmp_path: Path) -> None:
    import pytest
    with pytest.raises(RepoNotFoundError):
        find_repo_root(tmp_path)


def test_repo_paths_canonical(tmp_repo: Path) -> None:
    p = repo_paths(tmp_repo)
    assert p.root == tmp_repo
    assert p.config == tmp_repo / "config.json"
    assert p.planning == tmp_repo / ".planning"


def test_discover_and_parse(tmp_repo: Path) -> None:
    tasks = discover_tasks(tmp_repo)
    assert len(tasks) == 1
    t = tasks[0]
    assert t.id == "T-001"
    assert t.total_count == 4
    assert t.done_count == 0
    assert t.status == "open"


def test_next_task_id_after_T_001(tmp_repo: Path) -> None:
    assert next_task_id(tmp_repo) == "T-002"


def test_round_trip_byte_identical(tmp_repo: Path) -> None:
    src = tmp_repo / ".planning" / "T-001.md"
    original = src.read_bytes()
    doc = read_document(src)
    write_document(doc)
    assert src.read_bytes() == original


def test_set_checkbox_idempotent(tmp_repo: Path) -> None:
    src = tmp_repo / ".planning" / "T-001.md"
    doc = read_document(src)
    once = set_checkbox(doc.body, 0, True)
    twice = set_checkbox(once, 0, True)
    assert once == twice


def test_toggle_round_trip(tmp_repo: Path) -> None:
    src = tmp_repo / ".planning" / "T-001.md"
    original = src.read_bytes()
    doc = read_document(src)
    body1, _ = toggle_checkbox(doc.body, 0)
    write_document(with_body(doc, body1))
    doc = read_document(src)
    body2, _ = toggle_checkbox(doc.body, 0)
    write_document(with_body(doc, body2))
    assert src.read_bytes() == original


def test_atomic_write_creates_parents(tmp_path: Path) -> None:
    target = tmp_path / "new" / "deep" / "f.md"
    atomic_write_text(target, "hello\n", line_ending="\n")
    assert target.read_text(encoding="utf-8") == "hello\n"
