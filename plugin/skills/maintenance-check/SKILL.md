---
name: maintenance-check
description: Listet ueberfaellige und anstehende Pflege-/Wartungsarbeiten. Triggert bei "pflege faellig", "wartung anstehend", "was muss gewartet werden", "maintenance check", "pflegeplan".
type: skill
triggers:
  - "pflege faellig"
  - "wartung anstehend"
  - "was muss gewartet werden"
  - "maintenance check"
  - "pflegeplan"
  - "wartungsplan"
  - "was steht an"
---

# Pflege-Check

## Wann ausloesen
Wenn Mohammad wissen will, welche Wartung/Pflege ueberfaellig ist oder in den naechsten Wochen ansteht.

## Was tun
1. Wenn ein Zeitraum genannt wird ("naechste 14 Tage", "naechster Monat"), als `--lookahead N` durchreichen.
2. Sonst: `baraka maintenance` - lookahead kommt aus `config.json::maintenance_lookahead_days` (Default 30).
3. CLI-Output rendern als zwei DE-Sektionen:
   - **Ueberfaellig** (rot)
   - **Anstehend in den naechsten N Tagen** (gelb)
4. Wenn beides leer: "Aktuell nichts faelliges. Lehne dich zurueck."

## Beispiel
User: "Was muss in den naechsten 14 Tagen gewartet werden?"

Skill -> `baraka maintenance --lookahead 14` -> DE-Liste der faelligen Tasks mit T-ID + Titel + Datum.
