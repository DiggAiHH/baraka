"""DE output formatter - shared by all cli/commands modules.

ANSI colors only when sys.stdout.isatty(). Box-drawing for multi-line
summaries. Stderr-prefix for errors. Stdlib only - no colorama.
"""

from __future__ import annotations

import sys
from typing import Iterable

# ANSI escape sequences (stdlib by virtue of being just strings).
_RESET = "\033[0m"
_GREEN = "\033[32m"
_RED = "\033[31m"
_YELLOW = "\033[33m"
_BOLD = "\033[1m"
_DIM = "\033[2m"


def _isatty(stream) -> bool:
    try:
        return stream.isatty()
    except (AttributeError, ValueError):
        return False


def _colorize(text: str, color: str, stream) -> str:
    return f"{color}{text}{_RESET}" if _isatty(stream) else text


def ok(msg: str) -> None:
    """Print a success line to stdout."""
    print(_colorize(msg, _GREEN, sys.stdout))


def info(msg: str) -> None:
    """Print a neutral info line to stdout."""
    print(msg)


def warn(msg: str) -> None:
    """Print a yellow warning to stderr."""
    print(_colorize(f"Warnung: {msg}", _YELLOW, sys.stderr), file=sys.stderr)


def error(msg: str) -> None:
    """Print a red error to stderr, prefixed 'Fehler: '."""
    print(_colorize(f"Fehler: {msg}", _RED, sys.stderr), file=sys.stderr)


def box(title: str, lines: Iterable[str], width: int = 78) -> str:
    """Render a Unicode-box-drawn block. Returns a single string with
    embedded newlines; caller prints.
    """
    inner = width - 2
    out: list[str] = []
    title_str = f" {title} "
    pad_total = inner - len(title_str)
    left = pad_total // 2
    right = pad_total - left
    out.append("┌" + "─" * left + title_str + "─" * right + "┐")
    for line in lines:
        # Truncate or pad
        clipped = line if len(line) <= inner - 2 else line[: inner - 5] + "..."
        out.append("│ " + clipped.ljust(inner - 2) + " │")
    out.append("└" + "─" * inner + "┘")
    return "\n".join(out)


def section(title: str, rows: list[tuple[str, str]]) -> str:
    """Render 'key: value' rows under a bolded section title."""
    out: list[str] = []
    out.append(_colorize(title, _BOLD, sys.stdout))
    if not rows:
        out.append("  (leer)")
        return "\n".join(out)
    keylen = max(len(k) for k, _ in rows)
    for k, v in rows:
        out.append(f"  {k.ljust(keylen)}  {v}")
    return "\n".join(out)
