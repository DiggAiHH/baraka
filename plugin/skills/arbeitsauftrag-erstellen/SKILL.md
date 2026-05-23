---
name: arbeitsauftrag-erstellen
description: Legt einen neuen BARAKA-Arbeitsauftrag (T-NNN) an - mit Titel und Prioritaet. Triggert bei "neuen arbeitsauftrag", "neues projekt anlegen", "task erstellen", "diy projekt starten", "ich will ein neues projekt", "leg mir bitte einen task an".
type: skill
triggers:
  - "neuen arbeitsauftrag"
  - "neues projekt anlegen"
  - "task erstellen"
  - "arbeitsauftrag erstellen"
  - "diy projekt starten"
  - "neuen task anlegen"
  - "leg mir bitte einen task an"
  - "ich will ein neues projekt"
---

# Arbeitsauftrag erstellen

## Wann ausloesen
Wenn Mohammad einen neuen DIY-Auftrag, Task oder Projekt anlegen will. Er nennt typischerweise einen Titel ("K7 Heckenschere pruefen") und manchmal eine Prioritaet (P1=akut, P2=geplant, P3=normal, P4=irgendwann).

## Was tun
1. Parsen: Titel aus der Anfrage extrahieren (alles nach "anlegen", "erstellen", "task" usw.).
2. Prioritaet bestimmen: P1 wenn "dringend"/"akut"/"sofort", P2 wenn "wichtig"/"geplant", P3 wenn "normal"/"bald", P4 wenn "irgendwann"/"low". Default P3.
3. Bestaetigen: dem User Titel + Prioritaet + naechste T-NNN-ID zeigen, fragen "Anlegen?".
4. Bei "ja" via Bash: `cd <repo> && baraka new "<title>" --priority <P>`.
5. CLI-Output an User durchreichen (DE-Erfolgsmeldung mit Pfad zur neuen Datei).

## Beispiel
User: "Leg mir bitte einen Task an: K7 Heckenschere reinigen, ist nicht dringend."

Skill antwortet:
> Titel: **K7 Heckenschere reinigen**
> Prioritaet: **P4** (nicht dringend)
> Naechste ID: **T-010**
> Anlegen?

Bei "ja" -> `baraka new "K7 Heckenschere reinigen" --priority P4` -> Datei `.planning/T-010.md` ist erzeugt.
