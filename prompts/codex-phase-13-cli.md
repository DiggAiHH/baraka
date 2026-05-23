# Codex GPT-5.5 — Phase 13: BARAKA CLI Subcommands

> **You are Codex GPT-5.5**, executing the BARAKA CLI build under Opus 4.7's orchestration.
> **Date:** 2026-05-18. **Scope:** `cli/commands/` + `cli/tests/` only. **No other path.**

---

## 1. Mission

Wire up the six `baraka` subcommands. The argparse dispatcher (`cli/baraka.py`) already exists; it imports `cli.commands.<name>.run(repo_root, **kwargs)` for each subcommand. Your job is to write those six modules + a pytest suite that locks the behaviour.

You do NOT touch the engine. You do NOT touch `scripts/`, `dashboard/`, `focus/`. You only write inside `cli/commands/` and `cli/tests/`.

---

## 2. Hard constraints (Opus will reject the PR if any of these break)

- **Single subtree:** `git diff --stat` outside `cli/commands/` and `cli/tests/` must be empty.
- **Stdlib only.** No new entries in `pyproject.toml::dependencies`. `subprocess`, `webbrowser`, `pathlib`, `json`, `sys` are your friends.
- **Import only from `cli.core`.** Reach into `cli.core.markdown` etc. = merge-blocker.
- **PEP 8 + type annotations on every public signature.** `from __future__ import annotations` at the top of every file.
- **No `print()` for errors.** Use `sys.stderr` or `logging` (stdlib `logging`).
- **FROZEN scripts are subprocess-called, never re-implemented.** If you find yourself parsing `T-*.md` directly, stop — call `cli.core.parse_task` or shell out to `dashboard/generate-dashboard.py`.
- **Exit codes match INTERFACES.md sec 4.** `EXIT_OK=0`, `EXIT_USER_ERROR=1`, `EXIT_NO_REPO=2`, `EXIT_SUBPROCESS_FAILED=3`.
- **All user-facing strings DE.** Code comments + log messages EN.

Read `BARAKA-Repo/INTERFACES.md` sections 1, 3, 4, 6 in full before writing a single byte. Also `cli/baraka.py` (the dispatcher already calls into your modules — match its expectations).

---

## 3. Deliverables — exact file list

```
cli/commands/
├── new.py
├── focus.py
├── shop.py
├── maintenance.py
├── modulbuch.py
└── dashboard.py

cli/tests/
├── fixtures/
│   ├── T-001-sample.md       (copy of real T-001, sanitized)
│   └── config-sample.json
├── conftest.py               (tmp_path-based fake repo factory)
├── test_new.py
├── test_focus.py
├── test_shop.py
├── test_maintenance.py
├── test_modulbuch.py
├── test_dashboard.py
└── test_core_smoke.py        (lock the cli.core contract)
```

13 files. Each test file: ≥3 tests minimum (happy path, error path, idempotency or repeat-call).

---

## 4. Swarm plan — 8 parallel subagents

Spawn in one batch so they run concurrently. Each gets the full INTERFACES.md plus the relevant section of this brief.

| # | Subagent | Output | Reads |
|---|---|---|---|
| 1 | `cmd-new` | `cli/commands/new.py` | This brief sec 5.1 |
| 2 | `cmd-focus` | `cli/commands/focus.py` | sec 5.2 |
| 3 | `cmd-shop` | `cli/commands/shop.py` | sec 5.3 |
| 4 | `cmd-maintenance` | `cli/commands/maintenance.py` | sec 5.4 |
| 5 | `cmd-modulbuch` | `cli/commands/modulbuch.py` | sec 5.5 |
| 6 | `cmd-dashboard` | `cli/commands/dashboard.py` | sec 5.6 |
| 7 | `test-builder` | `cli/tests/**` (all 9 files) | sec 6 |
| 8 | `output-formatter` | reviews all 6 cmd outputs for DE-formatting consistency | sec 7 |

After all 8 return, run verification (sec 8) before reporting to Opus.

---

## 5. Subcommand specifications

Every module exports exactly one function:

```python
def run(repo_root: Path, **kwargs) -> int:
    """Return exit code per INTERFACES.md sec 4."""
```

### 5.1 `new`

Signature: `run(repo_root, *, title: str, priority: str) -> int`

Behaviour:
1. Mint next ID via `cli.core.next_task_id(repo_root)`.
2. Render a fresh task body from the template baked into `templates/task.template.md` if it exists, else from a constant in `new.py` (Vorbereitung/Ausführung/Nacharbeit, each with one placeholder `- [ ] (Schritt eintragen)`).
3. Write to `<repo>/.planning/<new-id>.md` via `cli.core.atomic_write_text(..., line_ending="\n")`.
4. Print `Angelegt: T-NNN (Priorität: P3) -> .planning/T-NNN.md` to stdout.
5. Return `EXIT_OK`.

Error: if a file with that ID somehow already exists (race), return `EXIT_USER_ERROR` with a friendly DE message.

### 5.2 `focus`

Signature: `run(repo_root, *, task: str | None) -> int`

Behaviour:
1. Load config, read `focus_server_port` (default 7842 if missing).
2. Build the command: `python <repo>/scripts/focus-server.py` with optional `--task T-NNN`.
3. `subprocess.Popen(...)` it in background, print `Focus-Server läuft auf http://localhost:<port>/focus/focus.html`.
4. Open the URL via `webbrowser.open(url, new=2)` unless `BARAKA_NO_OPEN=1` env var is set (test hook).
5. Return `EXIT_OK` immediately (the server keeps running in the foreground from the user's terminal).

Error: if `scripts/focus-server.py` is missing → `EXIT_USER_ERROR` with `"Fehler: scripts/focus-server.py nicht gefunden."`.

### 5.3 `shop`

Signature: `run(repo_root, *, query: str | None) -> int`

Behaviour:
1. Build the command: `python <repo>/scripts/geo-shopping.py` with optional `--query "..."`.
2. `subprocess.run(...)` with `check=False`, capture stdout, stream through to the user's terminal.
3. Return the subprocess return code (mapped: 0→EXIT_OK, non-zero→EXIT_SUBPROCESS_FAILED).

### 5.4 `maintenance`

Signature: `run(repo_root, *, lookahead: int | None) -> int`

Behaviour:
1. Resolve lookahead from arg or `config.json::maintenance_lookahead_days` or default 30.
2. Shell out to `python <repo>/scripts/maintenance-check.py --lookahead <N>`.
3. Capture stdout; if the script supports `--json`, parse it and re-render in DE grouped sections (Überfällig / In den nächsten N Tagen).
4. Return mapped exit code.

### 5.5 `modulbuch`

Signature: `run(repo_root, *, slug: str) -> int`

Behaviour:
1. Validate `slug` is kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`). If not → `EXIT_USER_ERROR` with DE message.
2. Shell out to `python <repo>/scripts/new-modulbuch.py <slug>`.
3. Return mapped exit code.

### 5.6 `dashboard`

Signature: `run(repo_root, *, no_open: bool) -> int`

Behaviour:
1. Shell out to `python <repo>/dashboard/generate-dashboard.py` to rebuild `data.js`.
2. If `no_open` is False, `webbrowser.open(<repo>/dashboard/dashboard.html, new=2)`.
3. Return mapped exit code.

---

## 6. Test specifications

`conftest.py` provides a `tmp_repo` fixture that builds a fake BARAKA repo inside `tmp_path`:
- `config.json` (sample)
- `.planning/T-001.md` (copy of the fixture)
- empty `scripts/`, `dashboard/`, `focus/` dirs with stub `*.py` files that just `print("ok"); sys.exit(0)`.

This lets every test run hermetically — no real-repo dependency.

For every command, write:
1. **happy path** — fake repo, command runs, exit 0, expected stdout substring present.
2. **no repo** — change CWD to `tmp_path` (no config.json), call dispatcher, expect `EXIT_NO_REPO`.
3. **idempotency / repeat** — for `new`: minting twice produces T-002, T-003. For `focus`, `shop`, etc: re-running doesn't crash on second invocation.

`test_core_smoke.py` locks the engine contract you depend on:
- `read_document(T-001) -> write_document -> bytes unchanged`.
- `set_checkbox(body, 0, True)` twice == once.
- `next_task_id(tmp_repo) == "T-002"` after inserting T-001.

Run with `pytest cli/tests -q`. Coverage target: 85% on `cli/commands/`.

---

## 7. Output formatting standard (Codex output-formatter)

All subcommand output to the user:
- DE language, no English fallback.
- One-line success: `Angelegt: T-009 (P2) -> .planning/T-009.md`
- Multi-line summary uses Unicode box drawing: `┌`, `─`, `│`, `└`. Right-pad to 80 cols.
- Errors go to stderr with prefix `Fehler: `.
- Use ANSI color only when `sys.stdout.isatty()`. Green for success, red for error, yellow for warning. `colorama` is forbidden — emit ANSI escape sequences directly (it's stdlib).

---

## 8. Verification before handing back to Opus

After all 8 subagents return:

1. `python -m cli.baraka --help` exits 0, lists all 6 subcommands.
2. `pytest cli/tests -q` passes (every test).
3. `python -c "import ast, pathlib; [ast.parse(p.read_text()) for p in pathlib.Path('cli').rglob('*.py')]"` succeeds (no syntax errors).
4. `grep -RIn 'from cli.core.markdown\|from cli.core.repo\|from cli.core.tasks' cli/commands cli/tests` returns nothing — all imports go through `cli.core` (the public surface).
5. `grep -RIn '^import \|^from ' cli/commands | grep -vE 'cli\.|^cli|stdlib|subprocess|webbrowser|pathlib|json|sys|os|re|typing|logging|argparse|dataclasses'` returns nothing — no PyPI imports leaked.
6. `pyproject.toml::dependencies` is still `[]`.

Report back to Opus with: pytest summary line, file tree, total LoC for `cli/commands/`, and "all 6 checks pass".
