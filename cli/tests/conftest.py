"""Shared pytest fixtures - builds hermetic fake BARAKA repos in tmp_path."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

# Make the repo importable regardless of where pytest is invoked from.
_REPO = Path(__file__).resolve().parents[2]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

FIXTURES = Path(__file__).parent / "fixtures"

_STUB_SCRIPT = """#!/usr/bin/env python3
import sys
print('STUB:', sys.argv[0], *sys.argv[1:])
sys.exit(0)
"""

_STUB_GENERATE = """#!/usr/bin/env python3
import json
from pathlib import Path
out = Path(__file__).parent / 'data.js'
out.write_text('const BARAKA_DATA = ' + json.dumps({'tasks': [], 'stats': {}}) + ';\\n')
print('stub generate-dashboard ok')
"""


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    """Build a fake BARAKA repo inside tmp_path and return its root.

    Contains:
      - config.json (sample)
      - .planning/T-001.md (copy of fixture)
      - scripts/{focus-server,geo-shopping,maintenance-check,new-modulbuch}.py (stubs)
      - dashboard/{dashboard.html, generate-dashboard.py (stub)}
      - focus/focus.html
    """
    shutil.copy(FIXTURES / "config-sample.json", tmp_path / "config.json")

    (tmp_path / ".planning").mkdir()
    shutil.copy(FIXTURES / "T-001-sample.md", tmp_path / ".planning" / "T-001.md")

    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("focus-server", "geo-shopping", "maintenance-check", "new-modulbuch"):
        (scripts / f"{name}.py").write_text(_STUB_SCRIPT, encoding="utf-8")

    dash = tmp_path / "dashboard"
    dash.mkdir()
    (dash / "generate-dashboard.py").write_text(_STUB_GENERATE, encoding="utf-8")
    (dash / "dashboard.html").write_text("<html><body>stub</body></html>", encoding="utf-8")

    focus = tmp_path / "focus"
    focus.mkdir()
    (focus / "focus.html").write_text("<html><body>focus stub</body></html>", encoding="utf-8")

    return tmp_path


@pytest.fixture(autouse=True)
def _no_browser_open(monkeypatch):
    """Suppress webbrowser.open for every test by default."""
    monkeypatch.setenv("BARAKA_NO_OPEN", "1")
