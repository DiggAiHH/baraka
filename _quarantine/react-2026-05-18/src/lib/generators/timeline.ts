import type { Task } from "@/lib/schemas";

export function criticalPath(tasks: Task[]): Task[] {
  const byId = new Map(tasks.map((task) => [task.id, task]));
  const memo = new Map<string, { startDay: number; endDay: number }>();

  const schedule = (task: Task): { startDay: number; endDay: number } => {
    const cached = memo.get(task.id);
    if (cached) {
      return cached;
    }

    const dependencyEnds = task.dependsOn
      .map((id) => byId.get(id))
      .filter((dependency): dependency is Task => dependency !== undefined)
      .map((dependency) => schedule(dependency).endDay);
    const startDay = dependencyEnds.length > 0 ? Math.max(...dependencyEnds) : 0;
    const result = { startDay, endDay: startDay + task.durationDays };
    memo.set(task.id, result);
    return result;
  };

  const scheduled = tasks.map((task) => ({ ...task, ...schedule(task), critical: false }));
  const projectEnd = Math.max(...scheduled.map((task) => task.endDay ?? 0), 0);
  const criticalIds = new Set<string>();
  const reverseDeps = new Map<string, Task[]>();

  for (const task of scheduled) {
    for (const dependencyId of task.dependsOn) {
      reverseDeps.set(dependencyId, [...(reverseDeps.get(dependencyId) ?? []), task]);
    }
  }

  const terminalTasks = scheduled.filter((task) => task.endDay === projectEnd);
  for (const task of terminalTasks) {
    markCritical(task, scheduled, reverseDeps, criticalIds);
  }

  return scheduled.map((task) => ({ ...task, critical: criticalIds.has(task.id) }));
}

function markCritical(
  task: Task,
  tasks: Task[],
  reverseDeps: Map<string, Task[]>,
  criticalIds: Set<string>,
): void {
  criticalIds.add(task.id);

  for (const dependencyId of task.dependsOn) {
    const dependency = tasks.find((candidate) => candidate.id === dependencyId);
    if (!dependency) {
      continue;
    }
    const successors = reverseDeps.get(dependency.id) ?? [];
    const dependencyFeedsCriticalTask = successors.some(
      (successor) => criticalIds.has(successor.id) && successor.startDay === dependency.endDay,
    );
    if (dependencyFeedsCriticalTask) {
      markCritical(dependency, tasks, reverseDeps, criticalIds);
    }
  }
}
