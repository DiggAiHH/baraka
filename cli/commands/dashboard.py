"""baraka dashboard [--no-open] - rebuild data.js and open dashboard.html."""

from __future__ import annotations

import os
import subprocess
import sys
import webbrowser
from pathlib import Path

from cli.core import repo_paths
from cli.commands import _format as fmt

EXIT_OK = 0
EXIT_USER_ERROR = 1
EXIT_SUBPROCESS_FAILED = 3


def run(repo_root: Path, *, no_open: bool = False) -> int:
    paths = repo_paths(repo_root)
    gen_script = paths.dashboard / "generate-dashboard.py"
    html = paths.dashboard / "dashboard.html"

    if not gen_script.exists():
        fmt.error(f"{gen_script} nicht gefunden.")
        return EXIT_USER_ERROR

    fmt.info("Erzeuge Dashboard-Daten...")
    cmd = [sys.executable, str(gen_script)]
    rc = subprocess.run(cmd, cwd=str(repo_root), check=False).returncode
    if rc != 0:
        fmt.error(f"generate-dashboard.py fehlgeschlagen (rc={rc})")
        return EXIT_SUBPROCESS_FAILED

    fmt.ok(f"data.js neu erzeugt: {paths.dashboard / 'data.js'}")

    if no_open or os.environ.get("BARAKA_NO_OPEN"):
        return EXIT_OK

    if html.exists():
        try:
            webbrowser.open(html.as_uri(), new=2)
            fmt.info(f"Browser geoeffnet: {html}")
        except webbrowser.Error:
            fmt.warn("Browser konnte nicht automatisch geoeffnet werden.")
    else:
        fmt.warn(f"{html} fehlt - bitte manuell oeffnen.")
    return EXIT_OK
