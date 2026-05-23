"""BARAKA CLI entry point - argparse dispatcher.

Skeleton owned by Opus. The subcommand implementations in cli/commands/
are Codex territory. Both layers import only from cli.core; see
INTERFACES.md at the repo root for the locked contract.
"""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from cli import __version__
from cli.core import RepoNotFoundError, find_repo_root

# Exit codes — kept stable across versions; documented in INTERFACES.md sec 4.
EXIT_OK: int = 0
EXIT_USER_ERROR: int = 1
EXIT_NO_REPO: int = 2
EXIT_SUBPROCESS_FAILED: int = 3


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="baraka",
        description=(
            "BARAKA CLI - DIY-Projekte ohne Doppelarbeit. "
            "Jeder Befehl arbeitet im erkannten BARAKA-Repo "
            "(siehe config.json am Root)."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"baraka {__version__}"
    )
    parser.add_argument(
        "--repo",
        type=str,
        default=None,
        help="Pfad zum Repo-Root (sonst Auto-Discovery ab CWD).",
    )

    sub = parser.add_subparsers(dest="cmd", metavar="<subcommand>")
    sub.required = True

    # ── baraka new ──────────────────────────────────────────────────────────
    p_new = sub.add_parser(
        "new",
        help="Neuen Arbeitsauftrag (T-NNN) anlegen.",
    )
    p_new.add_argument("title", help="Titel des Arbeitsauftrags.")
    p_new.add_argument(
        "--priority",
        choices=("P1", "P2", "P3", "P4"),
        default="P3",
        help="Priorität (Default: P3).",
    )

    # ── baraka focus ────────────────────────────────────────────────────────
    p_focus = sub.add_parser(
        "focus",
        help="Focus-Mode starten (focus-server.py + Browser).",
    )
    p_focus.add_argument(
        "--task",
        type=str,
        default=None,
        help="Spezifischer T-NNN zum Fokussieren.",
    )

    # ── baraka shop ─────────────────────────────────────────────────────────
    p_shop = sub.add_parser(
        "shop",
        help="Geo-Shopping-Route berechnen.",
    )
    p_shop.add_argument(
        "--query", type=str, default=None, help="Was wird gesucht."
    )

    # ── baraka maintenance ──────────────────────────────────────────────────
    p_maint = sub.add_parser(
        "maintenance",
        help="Wartung überprüfen (überfällig + anstehend).",
    )
    p_maint.add_argument(
        "--lookahead",
        type=int,
        default=None,
        help="Tage vorausschauen (Default aus config.json).",
    )

    # ── baraka modulbuch ────────────────────────────────────────────────────
    p_mb = sub.add_parser("modulbuch", help="Modulbuch-Eintrag generieren.")
    p_mb.add_argument("slug", help="Modulbuch-Slug (kebab-case).")

    # ── baraka dashboard ────────────────────────────────────────────────────
    p_dash = sub.add_parser(
        "dashboard",
        help="Dashboard-Daten neu erzeugen und Browser öffnen.",
    )
    p_dash.add_argument(
        "--no-open",
        action="store_true",
        help="Nur data.js erzeugen, Browser nicht öffnen.",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    # Resolve repo first - every subcommand needs it.
    try:
        from pathlib import Path
        repo_root = find_repo_root(Path(args.repo) if args.repo else None)
    except RepoNotFoundError as e:
        print(
            f"Fehler: Kein BARAKA-Repo gefunden ({e}).\n"
            f"Tipp: 'cd' in das Verzeichnis mit config.json, dann erneut.",
            file=sys.stderr,
        )
        return EXIT_NO_REPO

    # Dispatch — implementations live in cli/commands/ and are imported
    # lazily so that --help and --version work even before Codex's
    # command modules are filled in.
    try:
        if args.cmd == "new":
            from cli.commands import new as cmd
            return cmd.run(repo_root, title=args.title, priority=args.priority)
        if args.cmd == "focus":
            from cli.commands import focus as cmd
            return cmd.run(repo_root, task=args.task)
        if args.cmd == "shop":
            from cli.commands import shop as cmd
            return cmd.run(repo_root, query=args.query)
        if args.cmd == "maintenance":
            from cli.commands import maintenance as cmd
            return cmd.run(repo_root, lookahead=args.lookahead)
        if args.cmd == "modulbuch":
            from cli.commands import modulbuch as cmd
            return cmd.run(repo_root, slug=args.slug)
        if args.cmd == "dashboard":
            from cli.commands import dashboard as cmd
            return cmd.run(repo_root, no_open=args.no_open)
    except ModuleNotFoundError as e:
        print(
            f"Subcommand '{args.cmd}' ist noch nicht implementiert "
            f"(Codex-Output fehlt): {e}",
            file=sys.stderr,
        )
        return EXIT_SUBPROCESS_FAILED
    except NotImplementedError as e:
        print(
            f"Subcommand '{args.cmd}' Skeleton vorhanden, "
            f"Implementierung pending: {e}",
            file=sys.stderr,
        )
        return EXIT_SUBPROCESS_FAILED

    parser.error(f"Unbekanntes Kommando: {args.cmd}")
    return EXIT_USER_ERROR  # unreachable but keeps the type-checker happy


if __name__ == "__main__":
    sys.exit(main())
