"""BARAKA CLI core engine - Opus-owned.

Single source of truth for repo discovery, atomic markdown write-back,
and task introspection. Imported by both cli/commands/ (Codex territory)
and plugin/ (Kimi territory). Never modify without updating INTERFACES.md.
"""

from __future__ import annotations

from cli.core.markdown import (
    Document,
    atomic_write_text,
    parse_frontmatter,
    read_document,
    set_checkbox,
    toggle_checkbox,
    with_body,
    write_document,
)
from cli.core.repo import (
    REPO_MARKER,
    RepoNotFoundError,
    RepoPaths,
    find_repo_root,
    load_config,
    repo_paths,
)
from cli.core.tasks import (
    Step,
    Task,
    TaskNotFoundError,
    discover_tasks,
    next_task_id,
    parse_task,
    task_path,
)

__all__ = [
    "Document",
    "REPO_MARKER",
    "RepoNotFoundError",
    "RepoPaths",
    "Step",
    "Task",
    "TaskNotFoundError",
    "atomic_write_text",
    "discover_tasks",
    "find_repo_root",
    "load_config",
    "next_task_id",
    "parse_frontmatter",
    "parse_task",
    "read_document",
    "repo_paths",
    "set_checkbox",
    "task_path",
    "toggle_checkbox",
    "with_body",
    "write_document",
]
