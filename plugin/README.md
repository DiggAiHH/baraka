# BARAKA - Cowork Plugin

Cowork-Plugin fuer die [BARAKA-Methodik](https://github.com/wanderwellcare/baraka) - jedes DIY-Projekt wird zu einem vollstaendig geplanten Mini-Projekt mit WBS, Modulbuch, Focus-Mode, Geo-Shopping und Pflege-Erinnerungen.

## Voraussetzung

```bash
pipx install baraka-cli
baraka --version    # sollte >= 0.3.0 ausgeben
```

Cowork muss aus einem Verzeichnis arbeiten, das innerhalb eines BARAKA-Repos liegt (erkannt am `config.json` am Repo-Root).

## Verfuegbare Skills

| Slug | Trigger (Beispiele) | Was es macht |
|---|---|---|
| `arbeitsauftrag-erstellen` | "neuen arbeitsauftrag", "task erstellen" | Mintet T-NNN + schreibt Template |
| `focus-mode-starten` | "fokus modus", "konzentriert arbeiten" | Startet focus-server + Browser |
| `modulbuch-generieren` | "modulbuch fuer", "anleitung schreiben" | Erzeugt Modulbuch-Eintrag |
| `shopping-route` | "einkaufsroute", "wo kaufe ich" | OSM-basierte Baumarkt-Route |
| `maintenance-check` | "pflege faellig", "wartung anstehend" | Listet ueberfaellige + anstehende Pflege |

## Verfuegbare /-Commands

| Command | Was es macht |
|---|---|
| `/baraka-new` | One-shot: Arbeitsauftrag anlegen |
| `/baraka-focus` | One-shot: Focus-Mode starten |
| `/baraka-shop` | One-shot: Shopping-Route berechnen |

## Wo lebt mein Repo?

Die `baraka` CLI sucht beim Start nach `config.json` - sie laeuft im aktuellen Verzeichnis los und arbeitet sich nach oben durch. Das erste Verzeichnis mit `config.json` ist der Repo-Root.

## Bekannte Grenzen (v0.1.0)

- Windows-native PowerShell-Wrapper noch nicht im Plugin gebuendelt (CLI-Aufruf via Bash/WSL erwartet).
- Cross-Repo-Skills nicht unterstuetzt - jede Cowork-Session arbeitet in genau einem BARAKA-Repo.
- Skills rufen die CLI ueber `bash` auf - kein direkter Python-Import in den Cowork-Prozess.

## Lizenz

MIT
