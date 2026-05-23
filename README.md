# BARAKA

> DIY ohne Doppelarbeit - jedes Heimprojekt wird zu einem vollstaendig geplanten Mini-Projekt.

BARAKA ist eine Methodik plus Toolkit, die jede Haushalts- oder DIY-Aufgabe als Mini-Projekt behandelt: Definition, Plan, drei Phasen (Vorbereitung / Ausfuehrung / Nacharbeit), Modulbuch, visuelles Dashboard, Wartungsplan.

## Stack (locked since 2026-05-11)

- **Frontend:** Vanilla HTML + CSS + JS, kein Framework, kein Build-Step. Funktioniert mit `file://`.
- **Backend/Scripting:** Python 3 stdlib, kein pip, kein venv. Windows-kompatibel.
- **Storage:** Markdown als Source-of-Truth, JSON als Dashboard-Cache (`data.json` + `data.js`).
- **CLI/Plugin (Phase 13):** stdlib-only `baraka` CLI plus Cowork-Plugin (siehe `cli/` und `plugin/`).
- **Geo-Daten:** OSM Overpass + Nominatim, kostenlos.

## Verzeichnis-Layout

```
BARAKA-Repo/
├── cli/             baraka CLI - argparse dispatcher + 6 Subcommands (Python stdlib)
├── plugin/          Cowork-Plugin - 5 Skills + 3 Slash Commands
├── scripts/         FROZEN - aktive Tools (focus-server, geo-shopping, ...)
├── dashboard/       Browser-Dashboard mit Live-Daten aus .planning/
├── focus/           Focus-Mode UI
├── templates/       Modulbuch-Template
├── website/         Public-facing Landing Page
├── .planning/       T-NNN.md Arbeitsauftraege (Source of Truth)
├── INTERFACES.md    cli/core Contract (locked)
└── config.json      home_location, focus_server_port, language, ...
```

## Schnellstart

```bash
# Engine + CLI installieren
pipx install -e ./cli/

# Neuen Arbeitsauftrag anlegen
baraka new "K7 Heckenschere pruefen" --priority P2

# Focus-Mode starten
baraka focus --task T-009

# Dashboard rebuilden + im Browser oeffnen
baraka dashboard
```

## Phasen-Status (2026-05-18)

| # | Phase | Status |
|---|---|---|
| 01-06 | Foundation -> Dashboard MVP | shipped |
| 07 | Geo/Shopping | shipped |
| 08 | Modulbuch | shipped |
| 09 | Focus-Mode | shipped |
| 10 | Pflege/Wartung | shipped |
| 11 | AR-Vorschau | shipped |
| 12 | Jasmin24-Pilot (M2) | aktiv |
| 13 | Plugin/CLI Packaging | shipped 2026-05-18 |

## Lizenz

MIT
