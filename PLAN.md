# Baraka DIY Project Command Center - Plan

## Zielbild

Baraka ist eine offline-first React-App fuer DIY-Projekte. Eine Projektbeschreibung ist die einzige Quelle der Wahrheit. WBS, BOM, Schnittliste, Einkauf, Timeline, Risiken, Inventar und Lessons werden deterministisch aus strukturierten Projektdaten abgeleitet und als Git-freundliche JSON/Markdown-Artefakte serialisierbar gehalten.

## Architektur

```mermaid
flowchart LR
  User[Projektbeschreibung] --> Project[Project Schema]
  Project --> Store[Zustand + Dexie]
  Project --> Generators[Pure Generators]
  Generators --> WBS[WBS / Tasks]
  Generators --> BOM[BOM]
  BOM --> Cutlist[Cutlist Optimizer]
  BOM --> Shopping[Shopping Consolidation]
  WBS --> Timeline[Critical Path]
  Project --> Risks[Risk Gate]
  Project --> Inventory[Tool Inventory]
  Project --> Lessons[Lessons Feed]
  UI[React Command Center] --> Store
  UI --> Generators
  Copilot[AI Co-Pilot] --> LLM[LLMProvider Interface]
  LLM --> Project
```

## Datenmodell

- `Project`: Projektmetadaten, Typ, Region, Budget, Startdatum, Dimensionen, Materialien, Arbeitsschritte, benoetigte Werkzeuge, Lessons.
- `BOMItem`: Normalisierte Materialposition mit Menge, Einheit, Lieferant, Preis, Einkaufsstatus und optionalen Zuschnittdimensionen.
- `CutPiece`: Zuzuschneidendes Teil mit Sheet-Zuordnung und Position. Output bleibt stabil sortiert.
- `ShoppingItem`: Konsolidierte Einkaufsposition pro Lieferant, Material und Einheit.
- `Task`: WBS-/Timeline-Task mit Phase, Dauer, Abhaengigkeiten, optionalem Critical-Path-Flag.
- `Risk`: Regelbasierter Risiko-/Genehmigungshinweis mit Schweregrad, Kategorie und Quellenhinweis.
- `Tool`: Werkzeugstatus: vorhanden, fehlt oder zu kaufen.
- `Lesson`: Abschlussnotiz fuer Projekt und spaetere Second-Brain-Uebernahme.

## Generator-Prinzipien

- Reine Funktionen ohne IO, Zeit- oder Zufallszugriff.
- Idempotent: gleiche Inputs erzeugen gleiche Outputs, keine Duplikate bei Re-Runs.
- Stable IDs: aus normalisierten fachlichen Keys statt UUIDs.
- Alle Outputs werden gegen Zod-Schemas parsebar gehalten.
- Magic Numbers werden als Konstanten benannt.

## Implementierungsreihenfolge

1. Projektsetup, README, Schemas, Templates.
2. Tests fuer Generatoren.
3. Generatoren: WBS, BOM, Cutlist, Shopping, Critical Path, Risks.
4. LLM-Interface mit OpenAI- und Kimi-Provider hinter Env-Auswahl.
5. Zustand/Dexie-Speicher und Dashboard-UI.
6. CI fuer Lint, Typecheck, Tests, Build.

## Offene Fragen

- 3D-/Skizzenimport startet als strukturiertes `components[]`-Modell; echte CAD-Dateiformate bleiben spaeter erweiterbar.
- Preisquellen sind initial Template-/Benutzerdaten, keine Live-Scrapes.
- DE/AT/CH Risikohinweise sind Entscheidungshilfen, keine Rechts- oder Statikberatung.
