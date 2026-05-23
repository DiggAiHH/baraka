# React Stack — Quarantine

**Date:** 2026-05-18
**Conductor:** Claude Opus 4.7 (Cowork session, on Mohammad's instruction "boil the ocean, optimize all work")

## What was here

A foreign React 18 + Vite + TypeScript + Tailwind + Vitest + Zod + Dexie + Zustand stack got injected by a prior session (between 2026-05-13 10:35 and 11:10 by file mtimes). It produced:

- `src/` — 12-ish TS/TSX files (schemas, generators, llm provider, Dexie storage, React CommandCenter)
- `index.html` (Vite entry), `package.json`, `pnpm-lock.yaml`, `tailwind.config.ts`, `tsconfig.json`, `vite.config.ts`, `vitest.config.ts`
- `eslint.config.js`, `postcss.config.js`, `.prettierrc`, `.env.example`
- `dist/` (build artifacts), `public/`, `memory/` (empty)
- `vite-dev.log`
- Overwritten `README.md` and `PLAN.md` describing the React stack (kept here as `README-react.md` and `PLAN-react.md`)
- `node_modules/` — 266 MB, **NOT moved** (would take too long over OneDrive sync); gitignored at repo root instead.

## Why it was moved

This violates the BARAKA architecture lock established in Phase 01 (memory `project_baraka_arch.md`):

> **Stack (locked 2026-05-11):**
> - Frontend: Vanilla HTML + CSS + JS. No React, no Vue, no npm, no build step.
> - Backend/scripting: Python 3 stdlib only.
> - Storage: Markdown as source of truth.

The whole BARAKA methodology exists to prevent "double work" — running parallel React + Python stacks for the same product is the worst case of that anti-pattern.

## How it was moved

Non-destructive `mv` into `_quarantine/react-2026-05-18/`. Nothing was deleted. `node_modules/` is gitignored but physically still at repo root because moving 266 MB over OneDrive sync would have taken many minutes; **Mohammad: delete `node_modules/` manually via Explorer if you want the disk space back.**

## How to undo (if you actually want the React stack)

```bash
cd BARAKA-Repo
mv _quarantine/react-2026-05-18/* .
mv _quarantine/react-2026-05-18/.prettierrc .
mv _quarantine/react-2026-05-18/.env.example .
# Restore the React README + PLAN:
mv README-react.md README.md
mv PLAN-react.md PLAN.md
# Reinstall if node_modules was deleted:
pnpm install
```

Then drop the `node_modules/` line from `.gitignore`.

## What replaced README.md + PLAN.md

The new root-level `README.md` and `PLAN.md` describe the actual BARAKA stack (vanilla HTML + Python stdlib + CLI). They were written by Opus on 2026-05-18 as part of Phase 13 completion.

## Open question for Mohammad

Was the React stack:
- (a) someone else's V2 experiment you wanted to keep? -> undo per above
- (b) an AI session that ignored your architecture lock? -> leave quarantined, eventually delete
- (c) a half-finished migration plan we should resurrect deliberately? -> needs a real decision

Phase 13 ships stack-agnostic, so this decision is **not blocking**. But the longer `_quarantine/` sits there, the more likely a future session will mistake it for active code.
