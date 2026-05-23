"""Task discovery and ID minting — Opus-owned.

A BARAKA task is a markdown file ``T-NNN.md`` (zero-padded to 3 digits)
living anywhere under ``.planning/``. The file has YAML frontmatter
(``id``, ``title``, ``priority``, optional ``lifecycle``, ``references``)
and a body of three phases — Vorbereitung, Ausführung, Nacharbeit — each
with GFM checkbox steps.

This module gives the CLI a stable, schema-aware view of those files. It
does NOT replicate dashboard data generation; for that, the CLI shells
out to the FROZEN ``dashboard/generate-dashboard.py`` script.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from cli.core.markdown import Document, read_document
from cli.core.repo import repo_paths

# Zero-pad-3 T-NNN. We accept up to 4 digits for future growth but always
# mint with 3 to match T-001…T-008 in the repo today.
_TASK_FILE_RE: re.Pattern[str] = re.compile(r"^T-(\d{3,4})\.md$")

# Phase regex — kept in sync with dashboard/generate-dashboard.py.
_PHASE_RE: re.Pattern[str] = re.compile(
    r"^#+\s*(Vorbereitung|Ausführung|Nacharbeit)\s*$", re.IGNORECASE
)

# Checkbox regex — kept in sync with markdown.py / generate-dashboard.py.
_STEP_RE: re.Pattern[str] = re.compile(r"^[\s]*-\s*\[([ xX])\]\s*(.+)$")

_MIN_ID_WIDTH: int = 3


# ── Errors ───────────────────────────────────────────────────────────────────


class TaskNotFoundError(FileNotFoundError):
    """Raised by :func:`task_path` when a requested T-NNN does not exist."""


# ── Step / Task models ───────────────────────────────────────────────────────


@dataclass(frozen=True)
class Step:
    """One checkbox line inside a task body."""

    index: int  # zero-based, document-wide
    phase: str  # "Vorbereitung" | "Ausführung" | "Nacharbeit" | "Allgemein"
    text: str
    done: bool


@dataclass(frozen=True)
class Task:
    """Structured view of a single T-NNN.md file.

    ``document`` carries the raw round-trippable file; ``steps`` is the
    derived checkbox view. ``meta`` is the flattened frontmatter dict —
    same semantics as ``dashboard/generate-dashboard.py``.
    """

    id: str
    title: str
    priority: str
    path: Path
    document: Document
    meta: dict[str, str]
    steps: tuple[Step, ...]

    @property
    def done_count(self) -> int:
        return sum(1 for s in self.steps if s.done)

    @property
    def total_count(self) -> int:
        return len(self.steps)

    @property
    def pct(self) -> float:
        return (
            round(self.done_count / self.total_count * 100, 1)
            if self.total_count
            else 0.0
        )

    @property
    def status(self) -> str:
        if self.total_count and self.done_count == self.total_count:
            return "done"
        if self.done_count > 0:
            return "active"
        return "open"


# ── Discovery ────────────────────────────────────────────────────────────────


def discover_tasks(root: Path | None = None) -> list[Task]:
    """Return every task under ``.planning/`` sorted by ID.

    Walks recursively, so phase sub-folders like
    ``.planning/phases/08-module-book/`` are included if they contain
    ``T-NNN.md`` files (currently none do — module-books are separate).
    """
    paths = repo_paths(root)
    if not paths.planning.exists():
        return []

    found: list[Task] = []
    for md_path in sorted(paths.planning.rglob("T-*.md")):
        if _TASK_FILE_RE.match(md_path.name):
            found.append(parse_task(md_path))
    return found


def parse_task(path: Path) -> Task:
    """Parse a single T-NNN.md file into a :class:`Task`."""
    doc = read_document(path)
    steps = _extract_steps(doc.body)
    return Task(
        id=doc.meta.get("id", path.stem),
        title=doc.meta.get("title", path.stem),
        priority=doc.meta.get("priority", "P4"),
        path=path,
        document=doc,
        meta=doc.meta,
        steps=steps,
    )


def _extract_steps(body: str) -> tuple[Step, ...]:
    current_phase = "Allgemein"
    steps: list[Step] = []
    for line in body.splitlines():
        phase_match = _PHASE_RE.match(line)
        if phase_match:
            current_phase = phase_match.group(1).capitalize()
            continue
        step_match = _STEP_RE.match(line)
        if step_match:
            steps.append(
                Step(
                    index=len(steps),
                    phase=current_phase,
                    text=step_match.group(2).strip(),
                    done=step_match.group(1).lower() == "x",
                )
            )
    return tuple(steps)


# ── ID minting + path resolution ─────────────────────────────────────────────


def next_task_id(root: Path | None = None) -> str:
    """Return the next zero-padded T-NNN id (e.g. ``"T-009"``).

    Reads the current ``.planning/`` directly — never trusts a cached
    counter. Pads to at least 3 digits; grows naturally past T-999.
    """
    tasks = discover_tasks(root)
    if not tasks:
        return f"T-{1:0{_MIN_ID_WIDTH}d}"

    max_n = 0
    for t in tasks:
        m = _TASK_FILE_RE.match(t.path.name)
        if m:
            max_n = max(max_n, int(m.group(1)))
    width = max(_MIN_ID_WIDTH, len(str(max_n + 1)))
    return f"T-{max_n + 1:0{width}d}"


def task_path(task_id: str, root: Path | None = None) -> Path:
    """Resolve ``T-NNN`` to its filesystem path.

    Raises :class:`TaskNotFoundError` if no matching file exists. If the
    same ID appears in multiple sub-folders (it shouldn't), the first
    match in sorted order wins.
    """
    paths = repo_paths(root)
    if not paths.planning.exists():
        raise TaskNotFoundError(f"{paths.planning} does not exist")
    for candidate in sorted(paths.planning.rglob(f"{task_id}.md")):
        return candidate
    raise TaskNotFoundError(f"{task_id} not found under {paths.planning}")
