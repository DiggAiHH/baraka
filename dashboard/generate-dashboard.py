#!/usr/bin/env python3
"""BARAKA Dashboard Data Generator.

Scans .planning/ for T-*.md files, parses task metadata and step progress,
and writes dashboard/data.json + dashboard/data.js for browser consumption.

Usage:
    python generate-dashboard.py
    python generate-dashboard.py --format json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

# ── Constants ────────────────────────────────────────────────────────────────

DASHBOARD_DIR = Path(__file__).resolve().parent
REPO_ROOT = DASHBOARD_DIR.parent
PLANNING_DIR = REPO_ROOT / ".planning"

_STEP_RE = re.compile(r"^[\s]*-\s*\[([ xX])\]\s*(.+)$")
_PHASE_RE = re.compile(r"^#+\s*(Vorbereitung|Ausführung|Nacharbeit)\s*$", re.IGNORECASE)


# ── Helpers ──────────────────────────────────────────────────────────────────


def parse_simple_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML-like frontmatter."""
    meta: dict[str, str] = {}
    if not text.startswith("---"):
        return meta, text
    end = text.find("\n---", 3)
    if end == -1:
        return meta, text
    front = text[3:end]
    body = text[end + 4 :]
    for raw in front.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, body


def parse_task(path: Path) -> dict:
    """Parse a single T-*.md file into a task dict."""
    content = path.read_text(encoding="utf-8")
    meta, body = parse_simple_frontmatter(content)
    lines = body.splitlines()

    steps: list[dict] = []
    current_phase = "Allgemein"
    for line in lines:
        if _PHASE_RE.match(line):
            current_phase = _PHASE_RE.match(line).group(1).capitalize()
            continue
        m = _STEP_RE.match(line)
        if m:
            steps.append(
                {
                    "index": len(steps),
                    "text": m.group(2).strip(),
                    "done": m.group(1).lower() == "x",
                    "phase": current_phase,
                }
            )

    done = sum(1 for s in steps if s["done"])
    total = len(steps)
    pct = round(done / total * 100, 1) if total else 0.0
    status = "done" if done == total and total > 0 else "active" if done > 0 else "open"

    # Determine current phase
    current_phase = "—"
    for s in steps:
        if not s["done"]:
            current_phase = s["phase"]
            break

    # Maintenance date parsing
    next_maint = None
    if "next_maintenance" in meta:
        try:
            next_maint = meta["next_maintenance"]
        except Exception:
            pass

    return {
        "id": path.stem,
        "title": meta.get("title", path.stem),
        "priority": meta.get("priority", "P4"),
        "status": status,
        "phase_current": current_phase,
        "progress": {"done": done, "total": total, "pct": pct},
        "next_maintenance": next_maint,
        "steps": steps,
    }


def generate_data() -> dict:
    """Generate the full dashboard dataset."""
    tasks: list[dict] = []
    if PLANNING_DIR.exists():
        for path in sorted(PLANNING_DIR.rglob("T-*.md")):
            try:
                tasks.append(parse_task(path))
            except Exception as exc:
                print(f"Warning: failed to parse {path}: {exc}", file=sys.stderr)

    overdue = []
    upcoming_30 = []
    today = datetime.now().date()
    for t in tasks:
        if t.get("next_maintenance"):
            try:
                d = datetime.strptime(t["next_maintenance"], "%Y-%m-%d").date()
                delta = (d - today).days
                if delta < 0:
                    overdue.append({"id": t["id"], "title": t["title"], "due": t["next_maintenance"], "days_overdue": -delta})
                elif delta <= 30:
                    upcoming_30.append({"id": t["id"], "title": t["title"], "due": t["next_maintenance"], "days_until": delta})
            except ValueError:
                pass

    return {
        "generated_at": datetime.now().isoformat(),
        "tasks": tasks,
        "stats": {
            "total": len(tasks),
            "open": sum(1 for t in tasks if t["status"] == "open"),
            "active": sum(1 for t in tasks if t["status"] == "active"),
            "done": sum(1 for t in tasks if t["status"] == "done"),
            "overdue": len(overdue),
            "upcoming_30": len(upcoming_30),
        },
        "maintenance": {
            "overdue": overdue,
            "upcoming_30": upcoming_30,
        },
    }


# ── Main ─────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="generate-dashboard.py",
        description="Generate BARAKA dashboard data files.",
    )
    parser.add_argument(
        "--format", choices=["json", "js"], default="js", help="Output format"
    )
    args = parser.parse_args(argv)

    data = generate_data()

    # Write data.json
    json_path = DASHBOARD_DIR / "data.json"
    try:
        json_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"Written: {json_path}")
    except OSError as exc:
        print(f"Error writing {json_path}: {exc}", file=sys.stderr)
        return 1

    # Write data.js (browser-loadable)
    js_path = DASHBOARD_DIR / "data.js"
    try:
        js_path.write_text(
            "const BARAKA_DATA = "
            + json.dumps(data, ensure_ascii=False, indent=2)
            + ";\n",
            encoding="utf-8",
        )
        print(f"Written: {js_path}")
    except OSError as exc:
        print(f"Error writing {js_path}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
