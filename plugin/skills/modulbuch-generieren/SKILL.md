---
name: modulbuch-generieren
description: Erzeugt einen neuen Modulbuch-Eintrag aus einem kebab-case-Slug. Triggert bei "modulbuch erstellen", "modulbuch fuer", "anleitung schreiben fuer", "modul dokumentieren".
type: skill
triggers:
  - "modulbuch erstellen"
  - "modulbuch fuer"
  - "neues modulbuch"
  - "modul dokumentieren"
  - "anleitung schreiben"
  - "modulbuch generieren"
---

# Modulbuch generieren

## Wann ausloesen
Wenn Mohammad ein neues Modulbuch (Wissens-/Anleitungseintrag) anlegen will. Er nennt typischerweise ein Geraet oder Thema ("K7 Heckenschere", "Pflasterreinigung").

## Was tun
1. Aus der Anfrage einen **kebab-case-Slug** ableiten: "K7 Heckenschere" -> `k7-heckenschere`. Regeln: nur a-z, 0-9 und Bindestriche, keine Umlaute (ae/oe/ue), keine Spaces.
2. Slug dem User zeigen, bestaetigen.
3. Via Bash: `cd <repo> && baraka modulbuch <slug>`.
4. CLI ruft `scripts/new-modulbuch.py` auf und legt `.planning/phases/08-module-book/<slug>-modulbuch.md` an.

## Beispiel
User: "Modulbuch fuer die K7 Heckenschere bitte."

Skill -> Slug-Vorschlag `k7-heckenschere`, Bestaetigung -> `baraka modulbuch k7-heckenschere`.
