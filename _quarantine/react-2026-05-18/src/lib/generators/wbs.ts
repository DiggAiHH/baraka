import type { Project, ProjectPhaseSchema, Task } from "@/lib/schemas";
import { stableId } from "./ids";
import type { z } from "zod";

type Phase = z.infer<typeof ProjectPhaseSchema>;

const PHASES: Phase[] = ["Idea", "Plan", "Source", "Build", "Test", "Handover"];

const DEFAULT_DURATIONS: Record<Phase, number> = {
  Idea: 1,
  Plan: 2,
  Source: 1,
  Build: 3,
  Test: 1,
  Handover: 1,
};

const PHASE_TITLES: Record<Phase, string> = {
  Idea: "Projektziel und Aufmass fixieren",
  Plan: "Planung, Masse und Arbeitspakete pruefen",
  Source: "Material, Werkzeuge und Lieferanten sichern",
  Build: "Bauausfuehrung abschliessen",
  Test: "Funktion, Sicherheit und Qualitaet testen",
  Handover: "Dokumentation und Lessons Learned abschliessen",
};

export function generateWBS(project: Project): Task[] {
  const explicitByPhase = new Map<Phase, (typeof project.workSteps)[number][]>();

  for (const phase of PHASES) {
    explicitByPhase.set(
      phase,
      project.workSteps.filter((step) => step.phase === phase),
    );
  }

  return PHASES.map((phase, index) => {
    const steps = explicitByPhase.get(phase) ?? [];
    const durationDays =
      steps.length > 0
        ? steps.reduce((total, step) => total + step.durationDays, 0)
        : DEFAULT_DURATIONS[phase];

    return {
      id: stableId(project.id, "wbs", phase),
      projectId: project.id,
      title: steps.length > 0 ? steps.map((step) => step.title).join(" + ") : PHASE_TITLES[phase],
      phase,
      durationDays,
      dependsOn: index === 0 ? [] : [stableId(project.id, "wbs", PHASES[index - 1])],
      critical: false,
    };
  });
}
