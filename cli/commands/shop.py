"""baraka shop [--query Q] - run the geo-shopping pipeline."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from cli.core import repo_paths
from cli.commands import _format as fmt

EXIT_OK = 0
EXIT_USER_ERROR = 1
EXIT_SUBPROCESS_FAILED = 3


def run(repo_root: Path, *, query: str | None = None) -> int:
    paths = repo_paths(repo_root)
    script = paths.scripts / "geo-shopping.py"
    if not script.exists():
        fmt.error(f"{script} nicht gefunden.")
        return EXIT_USER_ERROR

    cmd = [sys.executable, str(script)]
    if query:
        cmd += ["--query", query]

    fmt.info(f"Starte Geo-Shopping ({' '.join(cmd[1:])})...")
    rc = subprocess.run(cmd, cwd=str(repo_root), check=False).returncode
    return EXIT_OK if rc == 0 else EXIT_SUBPROCESS_FAILED
