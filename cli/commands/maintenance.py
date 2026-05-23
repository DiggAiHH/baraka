"""baraka maintenance [--lookahead N] - check overdue + upcoming maintenance."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from cli.core import load_config, repo_paths
from cli.commands import _format as fmt

EXIT_OK = 0
EXIT_USER_ERROR = 1
EXIT_SUBPROCESS_FAILED = 3


def run(repo_root: Path, *, lookahead: int | None = None) -> int:
    paths = repo_paths(repo_root)
    script = paths.scripts / "maintenance-check.py"
    if not script.exists():
        fmt.error(f"{script} nicht gefunden.")
        return EXIT_USER_ERROR

    if lookahead is None:
        cfg = load_config(repo_root)
        lookahead = int(cfg.get("maintenance_lookahead_days", 30))

    cmd = [sys.executable, str(script), "--lookahead", str(lookahead)]
    fmt.info(f"Pflege-Check (lookahead {lookahead} Tage)...")
    rc = subprocess.run(cmd, cwd=str(repo_root), check=False).returncode
    return EXIT_OK if rc == 0 else EXIT_SUBPROCESS_FAILED
