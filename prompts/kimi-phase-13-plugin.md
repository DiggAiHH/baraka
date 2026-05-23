# Kimi K2.6 — Phase 13: BARAKA Plugin (Cowork)

> **You are Kimi K2.6**, executing the BARAKA Cowork plugin build under Opus 4.7's orchestration.
> **Date:** 2026-05-18. **Scope:** `plugin/` subtree only. **No other path.**

---

## 1. Mission

Build the Cowork plugin that wraps the `baraka` CLI. Your output is a fully valid `.claude-plugin` package that ships 5 Skills + 3 Slash Commands + 1 README. Cowork users will discover and trigger BARAKA workflows through your Skills' trigger-phrase matching.

You do NOT touch the CLI engine. You do NOT touch `scripts/`, `dashboard/`, `focus/`, `cli/`. You only write inside `BARAKA-Repo/plugin/`.

---

## 2. Hard constraints (Opus will reject the PR if any of these break)

- **Single subtree:** every file you create lives under `BARAKA-Repo/plugin/`. `git diff --stat` outside `plugin/` must be empty.
- **DE user-facing, EN internal.** Skill trigger phrases and descriptions = German. Code comments, JSON keys, file names = English (kebab-case).
- **Skills invoke the CLI via subprocess.** Never `import cli.core`. The Skill's behaviour section instructs Cowork to run `baraka <cmd> [args]`, full stop.
- **plugin.json must validate** against the current Cowork plugin schema (manifest version, name, description, version, author, skills array, commands array).
- **No external dependencies.** No npm, no pip, no curl-to-CDN.
- **No PII, no secret keys.** README does not embed Mohammad's address or any API key.

Read `BARAKA-Repo/INTERFACES.md` sections 1, 5, 6 in full before writing a single byte.

---

## 3. Deliverables — exact file list

```
plugin/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   ├── arbeitsauftrag-erstellen/SKILL.md
│   ├── focus-mode-starten/SKILL.md
│   ├── modulbuch-generieren/SKILL.md
│   ├── shopping-route/SKILL.md
│   └── maintenance-check/SKILL.md
├── commands/
│   ├── baraka-new.md
│   ├── baraka-focus.md
│   └── baraka-shop.md
└── README.md
```

10 files. Nothing more, nothing less. No `node_modules`, no lockfiles, no editor configs.

---

## 4. Swarm plan — 7 parallel subagents

Spawn these in a single batch (one tool call, multiple agents) so they run concurrently. Each gets the relevant slice of this brief plus a pointer to `INTERFACES.md`.

| # | Subagent | Output | Pages of context |
|---|---|---|---|
| 1 | `skill-arbeitsauftrag` | `skills/arbeitsauftrag-erstellen/SKILL.md` | This brief sec 5.1 + INTERFACES sec 4 (the `new` row) |
| 2 | `skill-focus` | `skills/focus-mode-starten/SKILL.md` | This brief sec 5.2 + INTERFACES sec 4 (the `focus` row) |
| 3 | `skill-modulbuch` | `skills/modulbuch-generieren/SKILL.md` | This brief sec 5.3 + INTERFACES sec 4 (the `modulbuch` row) |
| 4 | `skill-shopping` | `skills/shopping-route/SKILL.md` | This brief sec 5.4 + INTERFACES sec 4 (the `shop` row) |
| 5 | `skill-maintenance` | `skills/maintenance-check/SKILL.md` | This brief sec 5.5 + INTERFACES sec 4 (the `maintenance` row) |
| 6 | `manifest-builder` | `.claude-plugin/plugin.json` + `commands/*.md` | This brief sec 6 + sec 7 |
| 7 | `readme-writer` | `README.md` | This brief sec 8 |

Wait for all 7 to return, then assemble + verify (sec 9) before reporting completion to Opus.

---

## 5. Skill specifications

Each `SKILL.md` follows this exact frontmatter shape:

```yaml
---
name: <slug>
description: <one-line DE trigger description, max 200 chars>
type: skill
triggers:
  - "<trigger phrase 1>"
  - "<trigger phrase 2>"
  - ...
---

# <Title DE>

## Wann auslösen
<DE prose, 2-4 sentences>

## Was tun
<DE step list — explicit subprocess command>

## Beispiel
<DE example user message + expected Skill behaviour>
```

### 5.1 `arbeitsauftrag-erstellen`

- **Triggers (DE, min 6):** "neuen arbeitsauftrag", "neues projekt anlegen", "task erstellen", "arbeitsauftrag erstellen", "diy projekt starten", "neuen task anlegen"
- **Behaviour:** parse the user's free-text request, extract title + priority (P1=akut, P2=geplant, P3=normal, P4=irgendwann), then run `baraka new "<title>" --priority <P>` from the Cowork Bash tool.
- **Confirm before write:** show the user the parsed title + priority + the next T-NNN that would be minted, ask "Anlegen?", only run on yes.

### 5.2 `focus-mode-starten`

- **Triggers:** "fokus modus", "konzentriert arbeiten", "focus mode", "fokus auf T-", "ich will fokussiert arbeiten", "ablenkungsfrei"
- **Behaviour:** if the user named a specific T-NNN, pass `--task T-NNN`. Otherwise run `baraka focus` and let the server pick the highest-priority active task.
- **Foreground vs background:** the focus-server is a long-running process. Instruct the user that Ctrl+C in the terminal stops it; offer to open `focus/focus.html` in their default browser via the OS open command.

### 5.3 `modulbuch-generieren`

- **Triggers:** "modulbuch erstellen", "modulbuch für", "neues modulbuch", "modul dokumentieren", "anleitung schreiben"
- **Behaviour:** extract a kebab-case slug from the user's request (e.g. "Modulbuch für K7 Heckenschere" → `k7-heckenschere`). Show the proposed slug, confirm, then `baraka modulbuch <slug>`.

### 5.4 `shopping-route`

- **Triggers:** "einkaufsroute", "wo kaufe ich", "geo shopping", "baumarkt route", "shopping liste", "wo gibts"
- **Behaviour:** if the user named a query (item, material), pass `--query "..."`. Otherwise run `baraka shop` and let it derive shopping needs from open T-NNN BOM data. Mention OSM/Overpass as the source so the user knows it's free and rate-limited.

### 5.5 `maintenance-check`

- **Triggers:** "pflege fällig", "wartung anstehend", "was muss gewartet werden", "maintenance check", "pflegeplan"
- **Behaviour:** `baraka maintenance` with optional `--lookahead N`. Render the output as a short DE bullet list grouped into "Überfällig" and "In den nächsten N Tagen".

---

## 6. plugin.json

Required fields (Cowork manifest schema):

```json
{
  "manifest_version": 1,
  "name": "baraka",
  "display_name": "BARAKA - DIY ohne Doppelarbeit",
  "description": "Cowork-Plugin für die BARAKA-Methodik: jedes DIY-Projekt wird zu einem vollständig geplanten Mini-Projekt.",
  "version": "0.1.0",
  "author": { "name": "Mohammad Nasser Abbadi" },
  "license": "MIT",
  "skills": [
    { "name": "arbeitsauftrag-erstellen", "path": "skills/arbeitsauftrag-erstellen/SKILL.md" },
    { "name": "focus-mode-starten",       "path": "skills/focus-mode-starten/SKILL.md" },
    { "name": "modulbuch-generieren",     "path": "skills/modulbuch-generieren/SKILL.md" },
    { "name": "shopping-route",           "path": "skills/shopping-route/SKILL.md" },
    { "name": "maintenance-check",        "path": "skills/maintenance-check/SKILL.md" }
  ],
  "commands": [
    { "name": "baraka-new",   "path": "commands/baraka-new.md" },
    { "name": "baraka-focus", "path": "commands/baraka-focus.md" },
    { "name": "baraka-shop",  "path": "commands/baraka-shop.md" }
  ],
  "requirements": {
    "external_cli": ["baraka >=0.1.0 (pipx install baraka-cli)"]
  }
}
```

If the live Cowork schema differs, match the live schema and document the deviation in your handoff.

---

## 7. Slash commands

Each is a short markdown file Cowork loads as a one-shot command. Format:

```markdown
---
name: baraka-<cmd>
description: <DE one-liner>
---

# /baraka-<cmd>

<DE prose explaining what happens.>

Führt `baraka <cmd>` aus. Argumente: ...
```

Three to write: `baraka-new`, `baraka-focus`, `baraka-shop` — the most common standalone actions.

---

## 8. README.md

Audience: a Cowork user who just installed the plugin and wants to know what they get.

Required sections (DE):
1. **Was ist BARAKA?** — 2-3 sentences pointing at the methodology.
2. **Voraussetzung** — `pipx install baraka-cli` then `baraka --version` to confirm.
3. **Verfügbare Skills** — table: slug, trigger phrase examples, what it does.
4. **Verfügbare /-Commands** — table: slash, what it does.
5. **Wo lebt mein Repo?** — explain `find_repo_root()` behaviour (walks up for `config.json`).
6. **Bekannte Grenzen (v0.1.0)** — list: no Windows-native paths in commands yet, no cross-repo Skills, etc.

Max 200 lines. No emoji. No marketing copy.

---

## 9. Verification before handing back to Opus

After all 7 subagents return:

1. `find plugin -type f | sort` shows exactly the 10 files in sec 3.
2. `python -c "import json; json.load(open('plugin/.claude-plugin/plugin.json'))"` succeeds.
3. Each SKILL.md has valid YAML frontmatter and at least 6 trigger phrases.
4. `grep -rl "import cli" plugin/` returns nothing (no engine imports leaked).
5. `grep -rl "44287\|Baroper" plugin/` returns nothing (no PII leaked).
6. No file exceeds 8 KB.

Report back to Opus with the file tree, total byte count, and "all 6 checks pass".
