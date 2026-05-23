"""baraka new <title> [--priority P1..P4] - mint and write a new T-NNN.md."""

from __future__ import annotations

from pathlib import Path

from cli.core import atomic_write_text, next_task_id, repo_paths
from cli.commands import _format as fmt

# Default task body template - the three BARAKA phases with one placeholder
# step each. User edits in their editor after creation.
_TEMPLATE_BODY = """# {title}

## Vorbereitung
- [ ] (Schritt eintragen)

## Ausfuehrung
- [ ] (Schritt eintragen)

## Nacharbeit
- [ ] (Schritt eintragen)
"""

_TEMPLATE_FRONTMATTER = """---
id: {task_id}
title: {title}
priority: {priority}
lifecycle:
  next_maintenance: null
references:
  modulbuch: null
---
"""

EXIT_OK = 0
EXIT_USER_ERROR = 1


def run(repo_root: Path, *, title: str, priority: str) -> int:
    """Create .planning/T-NNN.md with a fresh template body.

    Returns EXIT_OK on success, EXIT_USER_ERROR if the file already
    exists (race condition - we don't overwrite).
    """
    paths = repo_paths(repo_root)
    paths.planning.mkdir(parents=True, exist_ok=True)

    task_id = next_task_id(repo_root)
    target = paths.planning / f"{task_id}.md"

    if target.exists():
        fmt.error(
            f"{target.name} existiert bereits - "
            "vermutlich Race-Condition. Bitte erneut versuchen."
        )
        return EXIT_USER_ERROR

    body = _TEMPLATE_FRONTMATTER.format(
        task_id=task_id, title=title, priority=priority
    ) + _TEMPLATE_BODY.format(title=title)

    atomic_write_text(target, body, line_ending="\n")

    relative = target.relative_to(repo_root)
    fmt.ok(f"Angelegt: {task_id} (Prioritaet: {priority}) -> {relative}")
    fmt.info(
        f"Naechster Schritt: oeffne {relative} im Editor und "
        "trage Vorbereitungs-/Ausfuehrungs-/Nacharbeitsschritte ein."
    )
    return EXIT_OK
