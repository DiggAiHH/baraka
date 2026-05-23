#!/usr/bin/env python3
"""BARAKA Focus Server — local HTTP API for task step tracking.

Serves task data from Markdown files and handles step ticking via POST /tick.
Uses only Python 3 stdlib. No external dependencies.

Routes:
    GET  /task/{id}      → Parse T-*.md, return JSON task object
    GET  /status/{id}    → Return progress stats for a task
    POST /tick           → Body {task_id, step_index} → write [x] atomically
    GET  /health         → {status: "ok", tasks_loaded: N}
    OPTIONS *            → CORS preflight

Usage:
    python focus-server.py
    python focus-server.py --port 9000

The server walks up from its script location to find a .planning/ directory.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, unquote

# ── Constants ────────────────────────────────────────────────────────────────

DEFAULT_PORT: int = 7842
CORS_HEADERS: dict[str, str] = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}

# Regex for parsing markdown steps and phases
_STEP_RE = re.compile(r"^[\s]*-\s*\[([ xX])\]\s*(.+)$")
_PHASE_RE = re.compile(r"^#+\s*(Vorbereitung|Ausführung|Nacharbeit)\s*$", re.IGNORECASE)

# ── Helpers ──────────────────────────────────────────────────────────────────


def find_repo_root(start: Path) -> Path | None:
    """Walk up from *start* looking for a directory that contains .planning/."""
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / ".planning").is_dir():
            return candidate
    return None


def parse_simple_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse a very simple YAML-like frontmatter block and return (meta, body).

    Only supports ``key: value`` pairs where value is a single-line scalar.
    """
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


# ── Task Parser ──────────────────────────────────────────────────────────────


class TaskParser:
    """Parse T-*.md files into structured task data."""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.planning_dir = repo_root / ".planning"

    def list_tasks(self) -> list[str]:
        """Return all task IDs found anywhere under .planning/."""
        tasks: list[str] = []
        if not self.planning_dir.exists():
            return tasks
        for path in self.planning_dir.rglob("T-*.md"):
            tasks.append(path.stem)
        return tasks

    def parse_task(self, task_id: str) -> dict | None:
        """Parse a task markdown file into a structured dict.

        Returns ``None`` when the task file cannot be found.
        """
        if not self.planning_dir.exists():
            return None
        for path in self.planning_dir.rglob(f"{task_id}.md"):
            return self._parse_file(path)
        return None

    def _parse_file(self, path: Path) -> dict:
        content = path.read_text(encoding="utf-8")
        meta, body = parse_simple_frontmatter(content)

        lines = body.splitlines()
        steps: list[dict] = []
        current_phase = "Allgemein"

        for line in lines:
            phase_match = _PHASE_RE.match(line)
            if phase_match:
                current_phase = phase_match.group(1).capitalize()
                continue

            step_match = _STEP_RE.match(line)
            if step_match:
                done = step_match.group(1).lower() == "x"
                text = step_match.group(2).strip()
                steps.append(
                    {
                        "index": len(steps),
                        "text": text,
                        "done": done,
                        "phase": current_phase,
                    }
                )

        title = meta.get("title") or self._extract_title(lines) or path.stem
        priority = meta.get("priority", "P4")

        return {
            "id": path.stem,
            "title": title,
            "priority": priority,
            "steps": steps,
        }

    @staticmethod
    def _extract_title(lines: list[str]) -> str | None:
        for line in lines:
            if line.startswith("# "):
                return line[2:].strip()
        return None

    def tick_step(self, task_id: str, step_index: int) -> bool:
        """Atomically tick a step in the markdown file.

        Walks every T-*.md under .planning/ looking for *task_id*.
        Counts checkboxes in document order; replaces the *step_index*-th one
        with ``[x]``.  Writes atomically via temp-file + rename.
        """
        if not self.planning_dir.exists():
            return False
        for path in self.planning_dir.rglob(f"{task_id}.md"):
            return self._tick_file(path, step_index)
        return False

    def _tick_file(self, path: Path, step_index: int) -> bool:
        content = path.read_text(encoding="utf-8")
        lines = content.splitlines()

        checkbox_count = 0
        modified = False
        tick_line = -1

        for i, line in enumerate(lines):
            if _STEP_RE.match(line):
                if checkbox_count == step_index:
                    # Replace [ ] or [x] with [x]
                    lines[i] = _STEP_RE.sub(r"- [x] \2", line, count=1)
                    tick_line = i
                    modified = True
                    break
                checkbox_count += 1

        if not modified:
            return False

        # Atomic write: write to .tmp → rename
        tmp_path = path.with_suffix(".tmp")
        try:
            tmp_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            tmp_path.replace(path)
        except OSError:
            # Clean up temp file on failure
            if tmp_path.exists():
                tmp_path.unlink()
            return False

        # Log tick to stdout
        timestamp = datetime.now().isoformat()
        step_text = lines[tick_line].strip()
        print(f"[TICK] {timestamp} — {path.stem} step {step_index}: {step_text}")
        return True


# ── HTTP Handler ─────────────────────────────────────────────────────────────


class FocusHandler(BaseHTTPRequestHandler):
    """Request handler for the BARAKA Focus API."""

    def log_message(self, format: str, *args: object) -> None:
        """Override to add ISO timestamps to access logs."""
        timestamp = datetime.now().isoformat()
        print(f"[{timestamp}] {self.address_string()} — {format % args}")

    def _send_cors_headers(self) -> None:
        for key, value in CORS_HEADERS.items():
            self.send_header(key, value)

    def _send_json(self, data: dict, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._send_cors_headers()
        self.end_headers()
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        self.wfile.write(payload.encode("utf-8"))

    def _send_error(self, message: str, status: int = 400) -> None:
        self._send_json({"error": message}, status)

    def do_OPTIONS(self) -> None:
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path.startswith("/task/"):
            task_id = path[len("/task/") :]
            task = self.server.task_parser.parse_task(task_id)
            if task is None:
                self._send_error(f"Task {task_id} not found", 404)
                return
            self._send_json(task)

        elif path.startswith("/status/"):
            task_id = path[len("/status/") :]
            task = self.server.task_parser.parse_task(task_id)
            if task is None:
                self._send_error(f"Task {task_id} not found", 404)
                return

            steps = task["steps"]
            done = sum(1 for s in steps if s["done"])
            total = len(steps)
            current = next(
                (i for i, s in enumerate(steps) if not s["done"]),
                total,
            )
            pct = round(done / total * 100, 1) if total > 0 else 0.0
            self._send_json(
                {
                    "task_id": task_id,
                    "step_done": done,
                    "step_total": total,
                    "current_step_index": current,
                    "pct": pct,
                }
            )

        elif path == "/health":
            tasks = self.server.task_parser.list_tasks()
            self._send_json({"status": "ok", "tasks_loaded": len(tasks)})

        else:
            self._send_error("Not found", 404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/tick":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                self._send_error("Invalid JSON body", 400)
                return

            task_id = data.get("task_id")
            step_index = data.get("step_index")
            if not task_id or step_index is None:
                self._send_error("Missing task_id or step_index", 400)
                return

            success = self.server.task_parser.tick_step(task_id, int(step_index))
            if success:
                self._send_json(
                    {"success": True, "task_id": task_id, "step_index": step_index}
                )
            else:
                self._send_error("Tick failed (task or step not found)", 404)
        else:
            self._send_error("Not found", 404)


# ── Server ───────────────────────────────────────────────────────────────────


class FocusServer(HTTPServer):
    def __init__(self, port: int, repo_root: Path) -> None:
        super().__init__(("localhost", port), FocusHandler)
        self.task_parser = TaskParser(repo_root)


# ── Main ─────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="focus-server.py",
        description="BARAKA Focus Server — local task-step API.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help=f"HTTP port (default: {DEFAULT_PORT} or value from config.json)",
    )
    args = parser.parse_args(argv)

    script_dir = Path(__file__).resolve().parent
    repo_root = find_repo_root(script_dir)

    if repo_root is None:
        print(
            "ERROR: Could not locate BARAKA repo root (.planning/ directory missing)",
            file=sys.stderr,
        )
        return 1

    # Load port from config.json if not overridden on CLI
    port = args.port
    if port is None:
        port = DEFAULT_PORT
        config_path = repo_root / "config.json"
        if config_path.exists():
            try:
                cfg = json.loads(config_path.read_text(encoding="utf-8"))
                port = int(cfg.get("focus_server_port", DEFAULT_PORT))
            except (json.JSONDecodeError, OSError, ValueError):
                pass

    server = FocusServer(port, repo_root)
    print(f"BARAKA Focus Server  http://localhost:{port}")
    print(f"Repo root: {repo_root}")
    print("Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down…")
        server.shutdown()

    return 0


if __name__ == "__main__":
    sys.exit(main())
