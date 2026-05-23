---
name: baraka-new
description: Legt einen neuen BARAKA-Arbeitsauftrag (T-NNN) an.
---

# /baraka-new

Erzeugt einen neuen BARAKA-Arbeitsauftrag. Fragt nach Titel und Prioritaet, dann ruft die CLI `baraka new "<title>" --priority <P>` auf.

Argumente:
- `<title>` (erforderlich) - Titel des Auftrags
- `--priority` (optional, Default P3) - eine von P1, P2, P3, P4
