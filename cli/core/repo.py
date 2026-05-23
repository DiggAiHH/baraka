"""Repo discovery and config loading — Opus-owned.

The BARAKA repo is identified by the presence of ``config.json`` at the
root. ``find_repo_root()`` walks up from the caller's CWD (or any given
path) until it finds the marker, mirroring how every existing script in
``scripts/`` and ``dashboard/`` resolves paths via ``Path(__file__).parent``.

Stdlib only.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

REPO_MARKER: str = "config.json"
"""Filename that marks the BARAKA repo root."""

# Folders the CLI may need to subprocess-call into. Never write to these;
# the existing scripts in ``scripts/`` are FROZEN per Phase 13 contract.
_KNOWN_FOLDERS: tuple[str, ...] = (
    "scripts",
    "dashboard",
    "focus",
    ".planning",
    "templates",
    "website",
    "assets",
    "cli",
    "plugin",
)


# ── Errors ───────────────────────────────────────────────────────────────────


class RepoNotFoundError(FileNotFoundError):
    """Raised when no ``config.json`` is found walking up from ``start``."""


# ── Path bundle ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class RepoPaths:
    """Frozen bundle of canonical paths under the repo root."""

    root: Path
    config: Path
    scripts: Path
    dashboard: Path
    focus: Path
    planning: Path
    templates: Path
    website: Path
    assets: Path
    cli: Path
    plugin: Path


# ── Discovery ────────────────────────────────────────────────────────────────


def find_repo_root(start: Path | None = None) -> Path:
    """Walk up from ``start`` (or CWD) until a directory containing
    ``config.json`` is found.

    Raises :class:`RepoNotFoundError` if the filesystem root is reached
    without finding the marker.
    """
    here = Path(start).resolve() if start is not None else Path.cwd().resolve()
    if here.is_file():
        here = here.parent

    for candidate in (here, *here.parents):
        if (candidate / REPO_MARKER).is_file():
            return candidate

    raise RepoNotFoundError(
        f"No BARAKA repo found above {here!s} (looking for {REPO_MARKER})"
    )


def repo_paths(root: Path | None = None) -> RepoPaths:
    """Return a :class:`RepoPaths` bundle for ``root`` (defaults to
    auto-discovery via :func:`find_repo_root`).

    The paths are returned regardless of whether the folders currently
    exist — Phase 13's ``cli/`` and ``plugin/`` are created by their
    respective swarms after this call.
    """
    r = Path(root) if root is not None else find_repo_root()
    return RepoPaths(
        root=r,
        config=r / REPO_MARKER,
        scripts=r / "scripts",
        dashboard=r / "dashboard",
        focus=r / "focus",
        planning=r / ".planning",
        templates=r / "templates",
        website=r / "website",
        assets=r / "assets",
        cli=r / "cli",
        plugin=r / "plugin",
    )


# ── Config ───────────────────────────────────────────────────────────────────


def load_config(root: Path | None = None) -> dict[str, object]:
    """Load and return the parsed ``config.json``.

    Schema (as of 2026-05-18, v1.0.0)::

        {
          "home_location": { "postleitzahl", "strasse", "lat", "lon" },
          "focus_server_port": int,
          "language": "de" | "en",
          "maintenance_lookahead_days": int,
          "project_name": str,
          "version": str
        }

    Unknown keys are passed through. This function does not validate;
    schema enforcement belongs in the command layer, not the engine.
    """
    paths = repo_paths(root)
    with paths.config.open(encoding="utf-8") as fh:
        return json.load(fh)
