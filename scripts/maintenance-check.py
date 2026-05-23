#!/usr/bin/env python3
"""BARAKA Maintenance Check — upcoming and overdue maintenance tasks.

Scans all T-*.md files for ``lifecycle.next_maintenance`` dates and prints a
colour-coded table grouped by urgency.  Can also emit JSON for dashboard
consumption.

Usage:
    python maintenance-check.py
    python maintenance-check.py --format json
    python maintenance-check.py --days 60
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

# ── Constants ────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
PLANNING_DIR = REPO_ROOT / ".planning"

# ANSI colours (Windows 10+ supports these in PowerShell / cmd)
C_RED = "\033[91m"
C_ORANGE = "\033[38;5;208m"
C_YELLOW = "\033[93m"
C_GREEN = "\033[92m"
C_RESET = "\033[0m"
C_BOLD = "\033[1m"


# ── Helpers ──────────────────────────────────────────────────────────────────


def parse_simple_frontmatter(text: str) -> dict[str, str]:
    """Parse simple YAML-like frontmatter from markdown text."""
    meta: dict[str, str] = {}
    if not text.startswith("---"):
        return meta
    end = text.find("\n---", 3)
    if end == -1:
        return meta
    front = text[3:end]
    for raw in front.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta


def parse_date(value: str) -> datetime | None:
    """Parse YYYY-MM-DD string to datetime."""
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return None


def colour_for_days(days: int) -> str:
    """Return ANSI colour code based on days until/overdue maintenance."""
    if days < 0:
        return C_RED
    if days <= 30:
        return C_ORANGE
    if days <= 60:
        return C_YELLOW
    return C_GREEN


def label_for_days(days: int) -> str:
    """Human-readable urgency label."""
    if days < 0:
        return f"überfällig ({-days} Tage)"
    if days == 0:
        return "heute fällig"
    if days == 1:
        return "morgen fällig"
    return f"in {days} Tagen"


def scan_tasks() -> list[dict]:
    """Scan .planning/ for tasks with next_maintenance dates."""
    tasks: list[dict] = []
    if not PLANNING_DIR.exists():
        return tasks

    for path in PLANNING_DIR.rglob("T-*.md"):
        try:
            content = path.read_text(encoding="utf-8")
        except OSError:
            continue

        meta = parse_simple_frontmatter(content)
        maint_raw = meta.get("lifecycle.next_maintenance") or meta.get(
            "next_maintenance"
        )
        if not maint_raw:
            continue

        maint_date = parse_date(maint_raw)
        if not maint_date:
            continue

        tasks.append(
            {
                "id": path.stem,
                "title": meta.get("title", path.stem),
                "next_maintenance": maint_raw,
                "maintenance_date": maint_date,
            }
        )

    # Sort by date
    tasks.sort(key=lambda t: t["maintenance_date"])
    return tasks


def build_report(tasks: list[dict], today: datetime) -> dict:
    """Categorize tasks by urgency buckets."""
    overdue: list[dict] = []
    days_30: list[dict] = []
    days_60: list[dict] = []
    days_90: list[dict] = []

    for t in tasks:
        delta = (t["maintenance_date"] - today).days
        entry = {
            "id": t["id"],
            "title": t["title"],
            "due": t["next_maintenance"],
            "days_until": delta,
        }
        if delta < 0:
            overdue.append(entry)
        elif delta <= 30:
            days_30.append(entry)
        elif delta <= 60:
            days_60.append(entry)
        else:
            days_90.append(entry)

    return {
        "generated_at": today.isoformat(),
        "overdue": overdue,
        "due_30_days": days_30,
        "due_60_days": days_60,
        "due_90_days": days_90,
        "summary": {
            "overdue": len(overdue),
            "due_30_days": len(days_30),
            "due_60_days": len(days_60),
            "due_90_days": len(days_90),
            "total_tracked": len(tasks),
        },
    }


def print_table(report: dict) -> None:
    """Pretty-print a colour-coded maintenance table to stdout."""
    print(f"\n{C_BOLD}BARAKA Wartungs-Check{C_RESET}\n")

    sections = [
        ("[OVERDUE]  Überfällig", report["overdue"], C_RED),
        ("[<=30d]    <= 30 Tage", report["due_30_days"], C_ORANGE),
        ("[<=60d]    <= 60 Tage", report["due_60_days"], C_YELLOW),
        ("[<=90d]    <= 90 Tage", report["due_90_days"], C_GREEN),
    ]

    has_any = False
    for title, items, colour in sections:
        if not items:
            continue
        has_any = True
        print(f"{colour}{C_BOLD}{title}{C_RESET}")
        print(f"{'Task':<10} {'Titel':<35} {'Fällig':<15} {'Status'}")
        print("-" * 75)
        for it in items:
            label = label_for_days(it["days_until"])
            c = colour_for_days(it["days_until"])
            print(
                f"{it['id']:<10} {it['title'][:34]:<35} {it['due']:<15} {c}{label}{C_RESET}"
            )
        print()

    if not has_any:
        print("Keine Wartungstasks gefunden.")
        print("Tip: Füge ``lifecycle.next_maintenance: YYYY-MM-DD`` zu deinen Tasks hinzu.\n")

    summary = report["summary"]
    print(
        f"Zusammenfassung: {summary['total_tracked']} Tasks tracked | "
        f"{C_RED}{summary['overdue']} ueberfaellig{C_RESET} | "
        f"{C_ORANGE}{summary['due_30_days']} <=30 Tage{C_RESET} | "
        f"{C_YELLOW}{summary['due_60_days']} <=60 Tage{C_RESET} | "
        f"{C_GREEN}{summary['due_90_days']} <=90 Tage{C_RESET}\n"
    )


# ── Main ─────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="maintenance-check.py",
        description="Check upcoming maintenance tasks.",
    )
    parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format (default: table)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Maximum lookahead in days (default: 90)",
    )
    parser.add_argument(
        "--no-colour", "--no-color", action="store_true", help="Disable ANSI colours"
    )
    args = parser.parse_args(argv)

    global C_RED, C_ORANGE, C_YELLOW, C_GREEN, C_RESET, C_BOLD
    if args.no_colour:
        C_RED = C_ORANGE = C_YELLOW = C_GREEN = C_RESET = C_BOLD = ""

    tasks = scan_tasks()
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    report = build_report(tasks, today)

    # Filter by --days
    cutoff = args.days
    for key in ("due_30_days", "due_60_days", "due_90_days"):
        report[key] = [it for it in report[key] if it["days_until"] <= cutoff]

    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_table(report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
