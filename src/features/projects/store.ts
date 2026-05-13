import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Project } from "@/lib/schemas";
import { demoProjects } from "@/templates/demoProjects";

type ProjectState = {
  projects: Project[];
  activeProjectId: string;
  setActiveProject: (projectId: string) => void;
  upsertProject: (project: Project) => void;
};

export const useProjectStore = create<ProjectState>()(
  persist(
    (set) => ({
      projects: demoProjects,
      activeProjectId: demoProjects[0]?.id ?? "",
      setActiveProject: (projectId) => set({ activeProjectId: projectId }),
      upsertProject: (project) =>
        set((state) => ({
          projects: [
            ...state.projects.filter((candidate) => candidate.id !== project.id),
            project,
          ].sort((left, right) => left.name.localeCompare(right.name)),
          activeProjectId: project.id,
        })),
    }),
    { name: "baraka-project-state" },
  ),
);
