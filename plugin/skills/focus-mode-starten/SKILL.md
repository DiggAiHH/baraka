---
name: focus-mode-starten
description: Startet den BARAKA-Focus-Mode (focus-server.py auf Port 7842 + Browser). Triggert bei "fokus modus", "konzentriert arbeiten", "focus mode", "fokus auf T-", "ablenkungsfrei arbeiten".
type: skill
triggers:
  - "fokus modus"
  - "konzentriert arbeiten"
  - "focus mode"
  - "fokus auf T-"
  - "ich will fokussiert arbeiten"
  - "ablenkungsfrei"
  - "focus starten"
  - "konzentration"
---

# Focus-Mode starten

## Wann ausloesen
Wenn Mohammad konzentriert an einem oder mehreren Tasks arbeiten will. Optional nennt er eine T-NNN-ID; sonst waehlt der Server den hoechstprioritaetigen aktiven Task.

## Was tun
1. Wenn eine T-NNN-ID in der Nachricht steht (Regex `T-\d{3}`), uebergeben.
2. Via Bash: `cd <repo> && baraka focus [--task T-NNN]`.
3. CLI gibt URL aus (`http://localhost:7842/focus/focus.html`). Diese URL dem User mitteilen.
4. Hinweis: Server laeuft im Vordergrund des Terminals. Ctrl+C stoppt ihn.

## Beispiel
User: "Ich will jetzt fokussiert an T-008 arbeiten."

Skill -> `baraka focus --task T-008` -> "Focus-Server laeuft auf http://localhost:7842/focus/focus.html?task=T-008". Browser oeffnet automatisch (es sei denn `BARAKA_NO_OPEN=1`).
