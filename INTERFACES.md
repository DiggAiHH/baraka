# BARAKA Phase 13 — Interface Contract

> **Locked 2026-05-18.** Single source of truth. No swarm-PR modifies this file.
> Only Opus 4.7 (conductor) may amend, and only with a corresponding bump in `cli/__init__.py::__version__`.

This document defines what `cli/core/` exposes and what `cli/commands/` (Codex territory) and `plugin/skills/` (Kimi territory) are allowed to call. Anything not listed here is private — treat as if it didn't exist.

---

## 1. Stack contract

- **Python 3.10+** (uses `X | Y` union syntax, `from __future__ import annotations` everywhere).
- **Stdlib only.** Importing anything from PyPI is a merge-blocker.
- **UTF-8** everywhere. Line endings preserved as observed (CRLF on Windows-edited files, LF elsewhere).
- **Atomic writes only.** Never `open(...).write(...)` directly to a tracked file — go through `cli.core.write_document` or `cli.core.atomic_write_text`.
- **`scripts/`, `dashboard/`, `focus/` are FROZEN.** The CLI subprocess-calls them; it never re-implements them. If you need a behaviour they don't expose, file a request — don't fork.

---

## 2. Module map

```
cli/
  __init__.py            # version + package marker
  baraka.py              # argparse dispatcher (Codex builds)
  commands/              # one file per subcommand (Codex builds)
    new.py
    focus.py
    shop.py
    maintenance.py
    modulbuch.py
    dashboard.py
  core/                  # Opus-owned, frozen interface
    __init__.py          # re-exports the public API
    markdown.py          # atomic write, frontmatter, checkboxes
    repo.py              # repo discovery + config
    tasks.py             # T-NNN discovery + minting
  pyproject.toml         # pipx-installable, declares stdlib-only
  tests/                 # Codex builds; pytest, no fixtures touching real repo
```

Import only from `cli.core` (the package root re-exports everything public). Do not reach into `cli.core.markdown` etc. directly — that's an implementation detail and may be reshuffled.

---

## 3. Public API — `cli.core`

### 3.1 Repo discovery

```python
REPO_MARKER: str = "config.json"

class RepoNotFoundError(FileNotFoundError): ...

@dataclass(frozen=True)
class RepoPaths:
    root: Path
    config: Path
    scripts: Path
    dashboard: Path
    focus: Path
    planning: Path     # .planning/
    templates: Path
    website: Path
    assets: Path
    cli: Path
    plugin: Path

def find_repo_root(start: Path | None = None) -> Path:
    """Walk up from start (or cwd) until config.json is found.
    Raises RepoNotFoundError on miss."""

def repo_paths(root: Path | None = None) -> RepoPaths:
    """Return canonical path bundle. Auto-discovers root if omitted."""

def load_config(root: Path | None = None) -> dict[str, object]:
    """Parsed config.json. No schema validation — that's the command's job."""
```

**Contract:** `find_repo_root()` always returns an absolute path or raises. It never returns the filesystem root as a false positive. Commands MUST call `find_repo_root()` before any other core function unless they're explicitly testing.

### 3.2 Markdown read/write

```python
@dataclass(frozen=True)
class Document:
    path: Path
    frontmatter_text: str   # raw, with --- fences and trailing newline; LF-internal
    body: str               # LF-internal
    meta: dict[str, str]    # flattened frontmatter; READ-ONLY
    line_ending: str = "\n" # "\n" or "\r\n" — the file's original convention

def read_document(path: Path) -> Document: ...
def write_document(doc: Document) -> None: ...   # atomic, preserves line_ending
def with_body(doc: Document, new_body: str) -> Document: ...   # dataclasses.replace wrapper

def parse_frontmatter(text: str) -> tuple[dict[str, str], str, str]:
    """Returns (meta, frontmatter_text, body). text must be LF-normalised."""

def atomic_write_text(path: Path, content: str, line_ending: str = "\n") -> None:
    """For non-Document writes (new files). content is LF-internal."""

def set_checkbox(body: str, index: int, checked: bool) -> str:
    """Idempotent. Raises IndexError if out of range."""

def toggle_checkbox(body: str, index: int) -> tuple[str, bool]:
    """Returns (new_body, new_state). Raises IndexError if out of range."""
```

**Contract — round-trip guarantee:** for any tracked markdown file `F`,

```python
doc = read_document(F)
write_document(doc)
assert F.read_bytes() == original_bytes(F)
```

is true. Live-verified on T-001 (CRLF, 812 bytes) and T-008 (LF, 616 bytes) as of 2026-05-18.

**Contract — checkbox indexing:** indices are document-wide, 0-based, in source order. Matches the indexing used by `dashboard/generate-dashboard.py::parse_task`. So `index=0` is the first checkbox under "Vorbereitung" regardless of phase headers.

### 3.3 Task model

```python
@dataclass(frozen=True)
class Step:
    index: int    # 0-based, document-wide
    phase: str    # "Vorbereitung" | "Ausführung" | "Nacharbeit" | "Allgemein"
    text: str
    done: bool

@dataclass(frozen=True)
class Task:
    id: str            # e.g. "T-009"
    title: str
    priority: str      # "P1" .. "P4"
    path: Path
    document: Document
    meta: dict[str, str]
    steps: tuple[Step, ...]
    @property done_count: int
    @property total_count: int
    @property pct: float        # 0.0–100.0, rounded to 1 decimal
    @property status: str       # "open" | "active" | "done"

class TaskNotFoundError(FileNotFoundError): ...

def discover_tasks(root: Path | None = None) -> list[Task]:
    """All T-NNN.md anywhere under .planning/, sorted by id."""

def parse_task(path: Path) -> Task: ...

def next_task_id(root: Path | None = None) -> str:
    """Zero-padded T-NNN (min width 3). Always reads the disk; never caches."""

def task_path(task_id: str, root: Path | None = None) -> Path:
    """Resolve 'T-009' → filesystem path. Raises TaskNotFoundError on miss."""
```

---

## 4. CLI subcommand contract (Codex builds)

`baraka <subcommand> [options]` — argparse dispatcher in `cli/baraka.py`.

| Subcommand | Behaviour | Subprocess-calls |
|---|---|---|
| `baraka new <title> [--priority P1..P4]` | Mints next T-NNN, writes templated file via `atomic_write_text`. | `scripts/add-project.py` if it exists; otherwise pure-cli core. |
| `baraka focus [--task T-NNN]` | Starts `scripts/focus-server.py` on port from `config.json::focus_server_port`, opens `focus/focus.html`. | `scripts/focus-server.py` |
| `baraka shop [--query ...]` | Runs the geo-shopping pipeline. | `scripts/geo-shopping.py` |
| `baraka maintenance [--lookahead N]` | Lists overdue + upcoming maintenance. | `scripts/maintenance-check.py` |
| `baraka modulbuch <slug>` | Generates a Modulbuch entry. | `scripts/new-modulbuch.py` |
| `baraka dashboard [--no-open]` | Rebuilds `data.js` and opens `dashboard/dashboard.html`. | `scripts/dashboard.ps1` on Win, `dashboard/generate-dashboard.py` elsewhere. |

**Exit codes:**
- `0` success
- `1` user error (bad args, file not found, etc.) — print friendly DE message to stderr
- `2` repo not found — friendly DE message pointing at `cd` into a BARAKA repo
- `3` underlying script failed — bubble up its stderr

**Output:** human-readable DE by default. `--json` flag (where it makes sense) emits machine-readable JSON for the plugin layer.

**No flags Codex may invent.** If a command needs a new flag, propose it via INTERFACES.md amendment, don't ship it.

---

## 5. Plugin contract (Kimi builds)

`plugin/.claude-plugin/plugin.json` declares the Cowork plugin. Each Skill in `plugin/skills/<slug>/SKILL.md` is a trigger-phrase + behaviour spec that Cowork loads when the user's message matches.

| Skill slug | Trigger phrases (DE-first) | Maps to |
|---|---|---|
| `arbeitsauftrag-erstellen` | "neuen arbeitsauftrag", "neues projekt anlegen", "task erstellen" | `baraka new` |
| `focus-mode-starten` | "fokus modus", "konzentriert arbeiten", "focus mode" | `baraka focus` |
| `modulbuch-generieren` | "modulbuch erstellen", "modulbuch für ..." | `baraka modulbuch` |
| `shopping-route` | "einkaufsroute", "wo kaufe ich ...", "geo shopping" | `baraka shop` |
| `maintenance-check` | "pflege fällig", "wartung anstehend" | `baraka maintenance` |

**Skills MUST NOT** import or call `cli.core.*` directly. They invoke the `baraka` CLI as a subprocess (or via the Cowork Bash tool). This keeps the engine the single point of truth and makes the plugin survive any CLI refactor.

Three slash commands wrap the most common skills as one-shot Cowork commands:
- `plugin/commands/baraka-new.md`
- `plugin/commands/baraka-focus.md`
- `plugin/commands/baraka-shop.md`

---

## 6. Anti-double-work checks (every PR)

Both swarms MUST pass these before Opus merges:

1. **No script rewrites.** `git diff --stat scripts/ dashboard/ focus/` is empty.
2. **No `Baraka/` writes.** Originals are sacrosanct.
3. **No external deps.** `pip list --not-required` adds nothing; `pyproject.toml` declares stdlib only.
4. **No convention violations.** R-NNN/T-NNN IDs zero-padded, DE user-facing / EN internal, kebab-case for filenames, lowercase for module names.

---

## 7. Versioning

`cli.__version__` follows semver. Any change that breaks the contracts above is a major bump and requires a memory update.

- **0.1.0** (2026-05-18) — Phase 13 foundation: core engine + INTERFACES + briefings. CLI/plugin layers not yet built.
- **0.2.0** (planned) — CLI subcommands wired (Codex output merged).
- **0.3.0** (planned) — Plugin Skills shipped (Kimi output merged).
- **1.0.0** (planned) — Both layers stable, end-to-end Jasmin24 demo passes.
