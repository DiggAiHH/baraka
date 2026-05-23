#!/usr/bin/env python3
"""BARAKA Modulbuch Creator — interactive CLI wizard for module books.

Reads an existing task, pre-fills as much as possible from frontmatter and
Arbeitsauftrag, then interactively prompts for remaining sections.

Usage:
    python new-modulbuch.py
    python new-modulbuch.py --task T-001
    python new-modulbuch.py --help
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

# ── Constants ────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
PLANNING_DIR = REPO_ROOT / ".planning"
MODULE_BOOK_DIR = PLANNING_DIR / "phases" / "08-module-book"
TEMPLATE_PATH = REPO_ROOT / "templates" / "modulbuch.template.md"

_TASK_RE = re.compile(r"^[\s]*-\s*\[([ xX])\]\s*(.+)$")
_PHASE_RE = re.compile(r"^#+\s*(Vorbereitung|Ausführung|Nacharbeit)\s*$", re.IGNORECASE)


# ── Helpers ──────────────────────────────────────────────────────────────────


def parse_simple_frontmatter(text: str) -> dict[str, str]:
    """Parse simple YAML-like frontmatter."""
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


def read_task(task_id: str) -> dict | None:
    """Read a task markdown file and return parsed info."""
    if not PLANNING_DIR.exists():
        return None
    for path in PLANNING_DIR.rglob(f"{task_id}.md"):
        content = path.read_text(encoding="utf-8")
        meta = parse_simple_frontmatter(content)
        lines = content.splitlines()

        # Extract step count per phase
        phases: dict[str, list[str]] = {"Vorbereitung": [], "Ausführung": [], "Nacharbeit": []}
        current = "Allgemein"
        for line in lines:
            pm = _PHASE_RE.match(line)
            if pm:
                current = pm.group(1).capitalize()
                continue
            sm = _TASK_RE.match(line)
            if sm:
                phases.setdefault(current, []).append(sm.group(2).strip())

        return {
            "id": path.stem,
            "title": meta.get("title", path.stem),
            "priority": meta.get("priority", "P4"),
            "file": path,
            "phases": phases,
            "meta": meta,
        }
    return None


def load_template() -> str:
    """Load the modulbuch template or return a minimal fallback."""
    if TEMPLATE_PATH.exists():
        return TEMPLATE_PATH.read_text(encoding="utf-8")
    return "---\ntask_id: \"{{TASK_ID}}\"\ntitle: \"{{TITLE}}\"\n---\n\n# {{TITLE}}\n"


def prompt(question: str, default: str = "") -> str:
    """Ask the user a question and return their input."""
    if default:
        display = f"{question} [{default}]: "
    else:
        display = f"{question}: "
    try:
        answer = input(display)
    except EOFError:
        return default
    return answer.strip() if answer.strip() else default


def prompt_bool(question: str, default: bool = False) -> bool:
    """Ask a yes/no question."""
    suffix = " [Y/n]: " if default else " [y/N]: "
    answer = input(question + suffix).strip().lower()
    if not answer:
        return default
    return answer in ("y", "yes", "ja", "j")


def prompt_list(question: str) -> list[str]:
    """Prompt for a comma-separated list."""
    raw = prompt(question)
    return [x.strip() for x in raw.split(",") if x.strip()]


def generate_method_steps(phases: dict[str, list[str]]) -> str:
    """Generate a method section from existing task steps."""
    out = []
    for phase_name in ("Vorbereitung", "Ausführung", "Nacharbeit"):
        steps = phases.get(phase_name, [])
        if not steps:
            continue
        out.append(f"### {phase_name}")
        for i, step in enumerate(steps, 1):
            out.append(f'{i}. **{step}**')
            out.append('   - *(Detail ergänzen)*')
        out.append("")
    return "\n".join(out)


def generate_tools_table(phases: dict[str, list[str]]) -> str:
    """Heuristic: extract tool-like words from step texts."""
    known_tools = [
        "K5", "Hochdruckreiniger", "Schutzbrille", "Handschuhe", "Besen",
        "Wasserstrahl", "Fugensand", "Schlauch", "Pistole", "Düse",
        "Schraubenzieher", "Hammer", "Wasserwaage", "Maßband",
    ]
    found: set[str] = set()
    for steps in phases.values():
        for step in steps:
            for tool in known_tools:
                if tool.lower() in step.lower():
                    found.add(tool)

    if not found:
        return "| Tool / Material | Phase | Vorhanden? | Notizen |\n|-----------------|-------|------------|---------|\n| | V | [ ] | |\n"

    rows = []
    for tool in sorted(found):
        rows.append(f"| {tool} | V | [ ] | |")
    return "| Tool / Material | Phase | Vorhanden? | Notizen |\n|-----------------|-------|------------|---------|\n" + "\n".join(rows) + "\n"


def write_modulbuch(task_id: str, title: str, content: str) -> Path:
    """Write the module book markdown and update task frontmatter."""
    MODULE_BOOK_DIR.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    out_path = MODULE_BOOK_DIR / f"{slug}-modulbuch.md"
    out_path.write_text(content, encoding="utf-8")

    # Update task file frontmatter
    task_info = read_task(task_id)
    if task_info:
        task_path = task_info["file"]
        task_text = task_path.read_text(encoding="utf-8")
        rel_path = out_path.relative_to(PLANNING_DIR).as_posix()
        # Insert or update references.modulbuch
        if "references:" in task_text:
            if "modulbuch:" in task_text:
                task_text = re.sub(
                    r"(modulbuch:\s*).*",
                    rf"\1{rel_path}",
                    task_text,
                )
            else:
                task_text = task_text.replace(
                    "references:", f"references:\n  modulbuch: {rel_path}"
                )
        else:
            # Insert before first # heading
            task_text = re.sub(
                r"^(#\s+.*)$",
                rf"references:\n  modulbuch: {rel_path}\n\n\1",
                task_text,
                count=1,
                flags=re.MULTILINE,
            )
        task_path.write_text(task_text, encoding="utf-8")

    return out_path


# ── Main ─────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="new-modulbuch.py",
        description="Create a BARAKA module book interactively.",
    )
    parser.add_argument("--task", help="Task ID to base the module book on")
    args = parser.parse_args(argv)

    print("=" * 60)
    print(" BARAKA Modulbuch Creator")
    print("=" * 60)
    print()

    # Task ID
    task_id = args.task or prompt("Task-ID oder Slug (z.B. T-001)")
    if not task_id:
        print("Abbruch: Keine Task-ID angegeben.", file=sys.stderr)
        return 1

    task = read_task(task_id)
    if task is None:
        print(f"Warnung: Task {task_id} nicht gefunden. Neues Modulbuch wird trotzdem erstellt.")
        task = {
            "id": task_id,
            "title": task_id,
            "priority": "P4",
            "phases": {},
            "meta": {},
        }

    # Pre-fill title
    title = prompt("Titel des Modulbuchs", default=task["title"])

    # Load template
    template = load_template()
    today = datetime.now().strftime("%Y-%m-%d")
    content = (
        template
        .replace("{{TASK_ID}}", task_id)
        .replace("{{TITLE}}", title)
        .replace("{{DATE}}", today)
    )

    # Interactive sections
    print("\n--- Interaktive Eingabe (Enter = Standard/Skip) ---\n")

    # Tools
    if prompt_bool("Werkzeuge & Material aus Task-Schritten ableiten?", default=True):
        tools_table = generate_tools_table(task["phases"])
        content = content.replace(
            "| Tool / Material | Phase | Vorhanden? | Notizen |\n|-----------------|-------|------------|---------|\n|                 | V     | [ ]        |         |\n|                 | A     | [ ]        |         |\n|                 | N     | [ ]        |         |\n",
            tools_table,
        )

    # Time estimates
    total_time = prompt("Geschätzte Gesamtzeit (z.B. 02:30)", default="01:00")
    content = content.replace("~00:00 Std.", f"~{total_time} Std.")

    # Method steps
    if task["phases"] and prompt_bool("Methode aus bestehenden Task-Schritten übernehmen?", default=True):
        method = generate_method_steps(task["phases"])
        # Replace the empty method template with generated content
        content = re.sub(
            r"(## 4\. Methode — Schritt für Schritt\n)(.*?)(\n---\n## 5\. Qualitätsgates)",
            rf"\1\n{method}\n\3",
            content,
            flags=re.DOTALL,
        )

    # FAQ
    faq_entries = []
    if prompt_bool("FAQ-Einträge hinzufügen?", default=False):
        while True:
            q = prompt("Frage (leer = Ende)")
            if not q:
                break
            a = prompt("Antwort")
            faq_entries.append(f"**F: {q}**\nA: {a}\n")
    if faq_entries:
        faq_block = "\n".join(faq_entries)
        content = re.sub(
            r"(## 6\. FAQ — Häufige Fehler\n)(.*?)(\n---\n## 7\. Best Practices)",
            rf"\1\n{faq_block}\n\3",
            content,
            flags=re.DOTALL,
        )

    # Best practices
    bp_do = prompt("Best Practice: Was unbedingt tun? (kurz)", default="Schrittweise arbeiten, nicht hetzen")
    bp_avoid = prompt("Best Practice: Was vermeiden? (kurz)", default="Werkzeuge ungesichert liegen lassen")
    content = content.replace("- …\n- …\n\n### ❌ Avoid this\n- …\n- …", f"- {bp_do}\n\n### ❌ Avoid this\n- {bp_avoid}")

    # Video
    video = prompt("Video-URL (optional)", default="")
    if video:
        content = content.replace("https://www.youtube.com/watch?v=...", video)

    # Einkaufsliste
    if prompt_bool("Einkaufsliste hinzufügen?", default=False):
        items = prompt_list("Artikel (kommasepariert)")
        list_lines = [f"- [ ] {it} — ca. ? € — bei: [Shop]" for it in items]
        content = content.replace(
            "- [ ] Artikel 1 — ca. X € — bei: [Shop]\n- [ ] Artikel 2 — ca. X € — bei: [Shop]\n",
            "\n".join(list_lines) + "\n",
        )

    # Maintenance
    interval = prompt("Wartungsintervall (z.B. jährlich, halbjährlich)", default="jährlich")
    next_due = prompt("Nächste Fälligkeit (YYYY-MM-DD)", default="")
    content = content.replace(
        "|           | YYYY-MM-DD        |                |",
        f"| {interval} | {next_due or 'YYYY-MM-DD'} | |",
    )

    # Write file
    out_path = write_modulbuch(task_id, title, content)
    print(f"\n{'=' * 60}")
    print(f" Modulbuch erstellt:\n   {out_path}")
    print(f" Task-Referenz aktualisiert: {task_id}")
    print(f"{'=' * 60}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
