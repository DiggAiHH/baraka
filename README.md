# Baraka DIY Project Command Center

Local-first Web-App fuer DIY-Projektplanung ohne Wiederholungsarbeit. Eine Projektbeschreibung erzeugt WBS, BOM, Schnittliste, Einkauf, Timeline, Risiken, Inventar und Lessons als deterministische Artefakte.

## Quickstart

```bash
corepack enable
pnpm install
pnpm dev
pnpm test
pnpm typecheck
pnpm build
```

Optionaler LLM-Modus:

```bash
cp .env.example .env
# VITE_LLM_PROVIDER=openai oder kimi setzen und API-Key eintragen
```

Ohne API-Key laeuft die App vollstaendig lokal mit regelbasierten Generatoren.

## Architektur

```mermaid
flowchart LR
  Project[Project Zod Schema] --> Store[Zustand + IndexedDB/Dexie]
  Project --> Generators[Pure TS Generators]
  Generators --> WBS[WBS]
  Generators --> BOM[BOM]
  BOM --> Cutlist[Best-Fit-Decreasing Cutlist]
  BOM --> Shopping[Supplier Shopping List]
  WBS --> Timeline[Critical Path]
  Project --> Risks[DE/AT/CH Risk Gates]
  Project --> Lessons[DIY Second Brain]
  UI[React Command Center] --> Store
  UI --> Generators
  Copilot[AI Co-Pilot] --> LLM[OpenAI/Kimi Provider]
  LLM --> Project
```

## Struktur

- `src/lib/schemas`: Zod-Schemas fuer alle Artefakte.
- `src/lib/generators`: reine, idempotente Generator-Funktionen.
- `src/lib/llm`: Provider-Interface plus OpenAI- und Kimi-Implementierung.
- `src/features`: fachliche UI-/State-Slices.
- `src/templates`: Demo-Projekte und Projektvorlagen.
- `src/tests`: Unit-Tests fuer Generatoren und Schemas.

## Lizenz

MIT
