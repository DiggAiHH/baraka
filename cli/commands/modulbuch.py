"""baraka modulbuch <slug> - generate a Modulbuch entry."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from cli.core import repo_paths
from cli.commands import _format as fmt

EXIT_OK = 0
EXIT_USER_ERROR = 1
EXIT_SUBPROCESS_FAILED = 3

_KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def run(repo_root: Path, *, slug: str) -> int:
    if not _KEBAB_RE.match(slug):
        fmt.error(
            f"Slug '{slug}' ist kein gueltiges kebab-case "
            "(nur a-z, 0-9, Bindestriche)."
        )
        return EXIT_USER_ERROR

    paths = repo_paths(repo_root)
    script = paths.scripts / "new-modulbuch.py"
    if not script.exists():
        fmt.error(f"{script} nicht gefunden.")
        return EXIT_USER_ERROR

    cmd = [sys.executable, str(script), slug]
    rc = subprocess.run(cmd, cwd=str(repo_root), check=False).returncode
    return EXIT_OK if rc == 0 else EXIT_SUBPROCESS_FAILED
