"""Atomic markdown read/write engine - Opus-owned.

Guarantees:
  - Atomic write: temp file in same directory, fsync, os.replace.
    Either the new content is fully visible or the old one is - never a
    truncated half-write.
  - Byte-perfect round-trip: parse + write back without mutation yields
    the exact same bytes on disk, including the file's original line
    ending convention (CRLF on Windows-edited files, LF on others) and
    any trailing newline.
  - Idempotent checkbox toggle: re-applying the same set_checkbox()
    call produces an identical file. toggle_checkbox() flips state.
  - UTF-8 encoding throughout. Line endings are preserved as observed.

Stdlib only. Do not add dependencies.
"""

from __future__ import annotations

import os
import re
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path

# Matches a single GFM task-list checkbox line.
# Group 1 = leading whitespace, group 2 = state char, group 3 = label.
_STEP_RE: re.Pattern[str] = re.compile(r"^([\s]*)-\s*\[([ xX])\]\s*(.+)$")

_FENCE: str = "---"
_ENCODING: str = "utf-8"
_LF: str = "\n"
_CRLF: str = "\r\n"


@dataclass(frozen=True)
class Document:
    """A parsed markdown file with frontmatter preserved verbatim.

    frontmatter_text and body are stored with LF line endings for safe
    editing. line_ending records the original on-disk convention so
    write_document can faithfully recreate the source bytes.

    meta is the flattened key/value view that matches the semantics of
    dashboard/generate-dashboard.py. Read-only - to change frontmatter,
    edit frontmatter_text directly.
    """

    path: Path
    frontmatter_text: str
    body: str
    meta: dict[str, str]
    line_ending: str = _LF


def with_body(doc: Document, new_body: str) -> Document:
    """Return doc with body replaced. Wrapper around dataclasses.replace."""
    return replace(doc, body=new_body)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, str]:
    """Split text into (meta, frontmatter_text, body).

    text must already be LF-normalised. Matches the established BARAKA
    convention from dashboard/generate-dashboard.py: line-based key:value
    pairs, quoted values unquoted, indentation ignored so nested keys
    flatten (intentional and load-bearing - the dashboard expects
    next_maintenance to surface from under lifecycle:).
    """
    meta: dict[str, str] = {}
    if not text.startswith(_FENCE):
        return meta, "", text

    end = text.find(_LF + _FENCE, len(_FENCE))
    if end == -1:
        return meta, "", text

    closer_end = end + len(_LF) + len(_FENCE)
    if closer_end < len(text) and text[closer_end] == _LF:
        closer_end += 1

    frontmatter_text = text[:closer_end]
    body = text[closer_end:]

    inner = text[len(_FENCE):end]
    for raw in inner.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip('"').strip("'")

    return meta, frontmatter_text, body


def _detect_line_ending(raw_bytes: bytes) -> str:
    """Return CRLF if file uses CRLF anywhere, else LF.

    Policy: preserve whatever the file originally used so git diffs stay
    clean and Windows-edited files don't get rewritten when a Linux
    container runs the CLI.
    """
    return _CRLF if b"\r\n" in raw_bytes else _LF


def read_document(path: Path) -> Document:
    """Read a markdown file into a Document.

    Reads as bytes to detect the original line ending, then normalises
    to LF internally for safe editing.
    """
    raw_bytes = path.read_bytes()
    line_ending = _detect_line_ending(raw_bytes)
    text = raw_bytes.decode(_ENCODING).replace(_CRLF, _LF)
    meta, frontmatter_text, body = parse_frontmatter(text)
    return Document(
        path=path,
        frontmatter_text=frontmatter_text,
        body=body,
        meta=meta,
        line_ending=line_ending,
    )


def write_document(doc: Document) -> None:
    """Atomically write doc back to doc.path.

    Reconstructs frontmatter_text + body and converts internal LF back
    to the document's original line_ending.
    """
    text = doc.frontmatter_text + doc.body
    if doc.line_ending == _CRLF:
        text = text.replace(_LF, _CRLF)
    _atomic_write_bytes(doc.path, text.encode(_ENCODING))


def atomic_write_text(path: Path, content: str, line_ending: str = _LF) -> None:
    """Write content to path atomically with the given line ending.

    Entry point for callers not going through Document - for example the
    'new' command writing a freshly templated task. content must be
    LF-internal; this function translates to the requested line_ending.
    """
    if line_ending not in (_LF, _CRLF):
        raise ValueError(f"line_ending must be LF or CRLF, got {line_ending!r}")
    if line_ending == _CRLF:
        content = content.replace(_LF, _CRLF)
    _atomic_write_bytes(Path(path), content.encode(_ENCODING))


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    """Atomic byte-level write: temp file in same dir, fsync, replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            tmp_path.unlink()
        except FileNotFoundError:
            pass
        raise


def _enumerate_checkbox_lines(
    body: str,
) -> list[tuple[int, str, str, str, str]]:
    """Return (line_index, indent, state_char, label, raw_line) for each
    checkbox line in body. Position in the returned list is the
    document-wide checkbox index used by set/toggle_checkbox.
    """
    lines = body.split(_LF)
    out: list[tuple[int, str, str, str, str]] = []
    for i, line in enumerate(lines):
        m = _STEP_RE.match(line)
        if m:
            out.append((i, m.group(1), m.group(2), m.group(3), line))
    return out


def set_checkbox(body: str, index: int, checked: bool) -> str:
    """Set the index-th checkbox in body to checked.

    Idempotent: calling with the same arguments twice yields identical
    output. Raises IndexError if index is out of range.
    """
    steps = _enumerate_checkbox_lines(body)
    if index < 0 or index >= len(steps):
        raise IndexError(
            f"checkbox index {index} out of range "
            f"(document has {len(steps)} steps)"
        )

    line_index, indent, _state, label, raw = steps[index]
    new_state = "x" if checked else " "
    new_line = f"{indent}- [{new_state}] {label}"
    if new_line == raw:
        return body  # already in target state - true idempotency

    lines = body.split(_LF)
    lines[line_index] = new_line
    return _LF.join(lines)


def toggle_checkbox(body: str, index: int) -> tuple[str, bool]:
    """Flip the index-th checkbox.

    Returns (new_body, new_state) where new_state is True if the box is
    now checked.
    """
    steps = _enumerate_checkbox_lines(body)
    if index < 0 or index >= len(steps):
        raise IndexError(
            f"checkbox index {index} out of range "
            f"(document has {len(steps)} steps)"
        )
    _, _, state, _, _ = steps[index]
    currently_checked = state.lower() == "x"
    new_state = not currently_checked
    return set_checkbox(body, index, new_state), new_state
