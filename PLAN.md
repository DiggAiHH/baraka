# BARAKA - Aktueller Plan

> **Stand:** 2026-05-18 nach Phase 13.

## Was V1 abdeckt

Phases 01-13 sind alle live. Methodik + Tools + CLI + Plugin sind ausgerollt:

- `scripts/` — focus-server.py, geo-shopping.py, maintenance-check.py, new-modulbuch.py, add-project.py, gen-project-dashboard.py
- `dashboard/` — generate-dashboard.py + dashboard.html (light/dark, filters, progress, deadline panel) + shopping-view.html + modulbuch-view.html + ar-preview.html
- `focus/focus.html` — Focus-Mode UI
- `cli/` — `baraka` Command mit 6 Subcommands (new, focus, shop, maintenance, modulbuch, dashboard)
- `plugin/` — Cowork-Plugin mit 5 Skills + 3 Slash Commands
- `INTERFACES.md` — locked contract zwischen cli/core und allen Konsumenten

## Was als naechstes ansteht

1. **Phase 12 abschliessen** — Jasmin24-Pilot durchziehen, end-to-end Use-Case mit der frisch geshippten CLI.
2. **`pipx install baraka-cli` publishen** — pyproject ist ready, nur noch upload auf PyPI.
3. **Plugin in Cowork installierbar machen** — packaging in `.plugin` Bundle.
4. **`_quarantine/` aufloesen** — Entscheidung treffen ob React-Stack zurueck-soll oder geloescht wird (siehe `_quarantine/REACT-QUARANTINE.md`).

## Was bewusst NICHT auf dem Plan steht

- Cloud-Sync der Markdown-Quelldateien (Konflikt mit `Baraka/`-sakrosankt-Regel).
- Mobile-App.
- Multi-User-Modus.

V2-Wuensche -> `Turtuk/BARAKA-Ultra-Plan.md`.

## Architektur-Diagramm

```
+------------------+         +--------------------+
|   .planning/     |  read   |   dashboard/       |
|   T-NNN.md       +-------->+   generate-        |
|   (Source of     |         |   dashboard.py     |
|   Truth)         |         +---------+----------+
+--------+---------+                   |
         ^                             v
         |                    +--------+----------+
         | atomic-write       |   data.json       |
         |                    |   data.js         |
+--------+---------+          +--------+----------+
|   cli/core/      |                   |
|   markdown.py    |                   v
|   repo.py        |          +--------+----------+
|   tasks.py       |          |   dashboard.html  |
+--------+---------+          |   shopping-view   |
         ^                    |   modulbuch-view  |
         |                    |   ar-preview      |
+--------+---------+          +-------------------+
|   cli/baraka.py  |
|   + commands/    |
+--------+---------+
         ^
         |
+--------+---------+
|   plugin/        |  Cowork
|   Skills + /-cmd |  trigger phrases
+------------------+
```
