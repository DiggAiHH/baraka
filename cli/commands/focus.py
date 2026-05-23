"""baraka focus [--task T-NNN] - start the focus server and open the browser."""

from __future__ import annotations

import os
import subprocess
import sys
import webbrowser
from pathlib import Path

from cli.core import load_config, repo_paths
from cli.commands import _format as fmt

EXIT_OK = 0
EXIT_USER_ERROR = 1


def run(repo_root: Path, *, task: str | None = None) -> int:
    """Start scripts/focus-server.py in the background, open focus.html.

    The server runs in the foreground from the user's perspective -
    Ctrl+C in their terminal stops it. We Popen-detach so this function
    returns immediately.
    """
    paths = repo_paths(repo_root)
    server_script = paths.scripts / "focus-server.py"
    focus_html = paths.focus / "focus.html"

    if not server_script.exists():
        fmt.error(f"{server_script} nicht gefunden.")
        return EXIT_USER_ERROR

    cfg = load_config(repo_root)
    port = int(cfg.get("focus_server_port", 7842))

    cmd = [sys.executable, str(server_script), "--port", str(port)]
    if task:
        cmd += ["--task", task]

    # Spawn the server, don't wait. stdout/stderr stay attached to the
    # user's terminal so they see startup messages and Ctrl+C signals
    # propagate naturally.
    try:
        subprocess.Popen(cmd, cwd=str(repo_root))
    except (OSError, ValueError) as e:
        fmt.error(f"Focus-Server konnte nicht starten: {e}")
        return EXIT_USER_ERROR

    url = f"http://localhost:{port}/focus/focus.html"
    if task:
        url += f"?task={task}"

    fmt.ok(f"Focus-Server laeuft auf {url}")
    fmt.info(f"  Server-Skript:  {server_script}")
    fmt.info(f"  Focus-HTML:     {focus_html}")
    fmt.info("  Stoppen:        Ctrl+C im Server-Fenster")

    if not os.environ.get("BARAKA_NO_OPEN"):
        try:
            webbrowser.open(url, new=2)
        except webbrowser.Error:
            fmt.warn("Browser konnte nicht automatisch geoeffnet werden.")

    return EXIT_OK
