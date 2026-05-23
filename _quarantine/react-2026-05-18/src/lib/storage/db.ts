import Dexie, { type EntityTable } from "dexie";
import type { Lesson, Project } from "@/lib/schemas";

export type StoredProject = Project & {
  updatedAt: string;
};

export class BarakaDatabase extends Dexie {
  projects!: EntityTable<StoredProject, "id">;
  lessons!: EntityTable<Lesson, "id">;

  constructor() {
    super("baraka-diy-command-center");
    this.version(1).stores({
      projects: "id, name, type, region, updatedAt",
      lessons: "id, projectId, createdAt",
    });
  }
}

export const db = new BarakaDatabase();
