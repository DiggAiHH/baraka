import {
  AlertTriangle,
  Bot,
  Boxes,
  CheckCircle2,
  Hammer,
  ListChecks,
  NotebookTabs,
  PackageSearch,
  Scissors,
} from "lucide-react";
import { assessRisks, consolidateShopping, criticalPath, generateBOM, generateCutList, generateWBS } from "@/lib/generators";
import type { Project, StockSheet } from "@/lib/schemas";
import { useProjectStore } from "@/features/projects/store";

const defaultStockSheets: StockSheet[] = [
  {
    id: "standard-sheet-2500x1250",
    material: "Birke Multiplex 18mm",
    lengthMm: 2500,
    widthMm: 1250,
    thicknessMm: 18,
    supplier: "Bauhaus",
    unitPrice: 94,
  },
  {
    id: "larch-board-2000x140",
    material: "Laerche 28mm",
    lengthMm: 2000,
    widthMm: 140,
    thicknessMm: 28,
    supplier: "Holzhandel Nord",
    unitPrice: 18,
  },
];

export function CommandCenter() {
  const { projects, activeProjectId, setActiveProject } = useProjectStore();
  const project = projects.find((candidate) => candidate.id === activeProjectId) ?? projects[0];

  if (!project) {
    return <div className="min-h-screen bg-workshop-beige p-8 text-workshop-black">Kein Projekt geladen.</div>;
  }

  const bom = generateBOM(project);
  const wbs = criticalPath(generateWBS(project));
  const cutList = generateCutList(bom, defaultStockSheets);
  const shopping = consolidateShopping([bom]);
  const risks = assessRisks(project);
  const budgetUsed = Math.min(100, Math.round((bom.reduce((sum, item) => sum + item.totalPrice, 0) / project.budget) * 100));
  const timeUsed = Math.min(100, Math.round((wbs.reduce((sum, task) => sum + task.durationDays, 0) / 21) * 100));
  const health = risks.some((risk) => risk.severity === "critical") ? "Gate offen" : "Im Plan";

  return (
    <main className="min-h-screen bg-workshop-beige text-workshop-black">
      <TopBar phase={activePhase(wbs)} health={health} budgetUsed={budgetUsed} timeUsed={timeUsed} />
      <div className="grid min-h-[calc(100vh-80px)] grid-cols-1 border-t border-workshop-black/20 lg:grid-cols-[280px_1fr_340px]">
        <Sidebar projects={projects} activeProjectId={project.id} setActiveProject={setActiveProject} />
        <section className="space-y-4 p-4 lg:p-6">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-workshop-orange">{project.type} / {project.region}</p>
            <h1 className="text-3xl font-black">{project.name}</h1>
            <p className="max-w-3xl text-base text-workshop-black/75">{project.description}</p>
          </div>
          <div className="grid gap-4 xl:grid-cols-2">
            <MetricCard icon={<ListChecks />} title="WBS" value={`${wbs.length} Phasen`} detail={wbs.map((task) => task.phase).join(" -> ")} />
            <MetricCard icon={<Boxes />} title="BOM" value={`${bom.length} Positionen`} detail={`${shopping.length} konsolidierte Einkaufszeilen`} />
            <MetricCard icon={<Scissors />} title="Cutlist" value={`${cutList.length} Teile`} detail={`${new Set(cutList.map((piece) => `${piece.sheetId}-${piece.sheetIndex}`)).size} Platten/Bretter`} />
            <MetricCard icon={<AlertTriangle />} title="Risks" value={`${risks.length} Gates`} detail={risks.map((risk) => risk.title).join(" / ")} tone={risks.some((risk) => risk.severity === "critical") ? "alert" : "default"} />
            <MetricCard icon={<NotebookTabs />} title="Lessons" value={`${project.lessons.length} Notizen`} detail="Bereit fuer DIY Second Brain" />
          </div>
          <Timeline tasks={wbs} />
        </section>
        <RightRail project={project} risks={risks.length} />
      </div>
      <Footer project={project} />
    </main>
  );
}

function TopBar({ phase, health, budgetUsed, timeUsed }: { phase: string; health: string; budgetUsed: number; timeUsed: number }) {
  return (
    <header className="flex min-h-20 flex-wrap items-center justify-between gap-3 px-4 py-3 lg:px-6">
      <div className="flex items-center gap-3">
        <Hammer className="h-9 w-9 text-workshop-orange" />
        <div>
          <p className="text-sm font-bold uppercase">Baraka DIY Project Command Center</p>
          <p className="text-sm text-workshop-black/70">Phase: {phase}</p>
        </div>
      </div>
      <div className="grid grid-cols-3 gap-2 text-sm">
        <Badge label="Health" value={health} />
        <Badge label="Budget" value={`${budgetUsed}%`} />
        <Badge label="Time" value={`${timeUsed}%`} />
      </div>
    </header>
  );
}

function Sidebar({ projects, activeProjectId, setActiveProject }: { projects: Project[]; activeProjectId: string; setActiveProject: (id: string) => void }) {
  return (
    <aside className="border-b border-workshop-black/20 p-4 lg:border-b-0 lg:border-r">
      <p className="mb-3 text-xs font-black uppercase text-workshop-black/60">Projekte</p>
      <div className="space-y-2">
        {projects.map((project) => (
          <button
            key={project.id}
            type="button"
            onClick={() => setActiveProject(project.id)}
            className={`min-h-11 w-full rounded-md border px-3 py-2 text-left text-sm font-semibold ${
              project.id === activeProjectId
                ? "border-workshop-orange bg-workshop-orange text-white"
                : "border-workshop-black/20 bg-white/50"
            }`}
          >
            {project.name}
            <span className="mt-1 block text-xs opacity-75">{project.tags.join(", ")}</span>
          </button>
        ))}
      </div>
    </aside>
  );
}

function MetricCard({ icon, title, value, detail, tone = "default" }: { icon: React.ReactNode; title: string; value: string; detail: string; tone?: "default" | "alert" }) {
  return (
    <article className={`rounded-md border p-4 ${tone === "alert" ? "border-workshop-red bg-white" : "border-workshop-black/20 bg-white/60"}`}>
      <div className="mb-3 flex items-center justify-between">
        <div className="text-workshop-orange [&>svg]:h-6 [&>svg]:w-6">{icon}</div>
        <p className="text-xs font-black uppercase text-workshop-black/60">{title}</p>
      </div>
      <p className="text-2xl font-black">{value}</p>
      <p className="mt-1 line-clamp-2 text-sm text-workshop-black/70">{detail}</p>
    </article>
  );
}

function Timeline({ tasks }: { tasks: ReturnType<typeof criticalPath> }) {
  return (
    <section className="rounded-md border border-workshop-black/20 bg-white/60 p-4">
      <h2 className="mb-3 text-lg font-black">Timeline</h2>
      <div className="space-y-2">
        {tasks.map((task) => (
          <div key={task.id} className="grid grid-cols-[96px_1fr_64px] items-center gap-3 text-sm">
            <span className="font-bold">{task.phase}</span>
            <div className="h-3 rounded-sm bg-workshop-black/10">
              <div className={`h-3 rounded-sm ${task.critical ? "bg-workshop-orange" : "bg-workshop-green"}`} style={{ width: `${Math.min(100, task.durationDays * 18)}%` }} />
            </div>
            <span className="text-right">{task.durationDays} d</span>
          </div>
        ))}
      </div>
    </section>
  );
}

function RightRail({ project, risks }: { project: Project; risks: number }) {
  return (
    <aside className="border-t border-workshop-black/20 p-4 lg:border-l lg:border-t-0">
      <div className="rounded-md border border-workshop-black/20 bg-white/70 p-4">
        <div className="mb-3 flex items-center gap-2">
          <Bot className="h-6 w-6 text-workshop-orange" />
          <h2 className="font-black">AI Co-Pilot</h2>
        </div>
        <p className="text-sm text-workshop-black/75">Generatoren aktiv fuer {project.name}. LLM bleibt offline, bis ein API-Key gesetzt ist.</p>
        <button className="mt-4 flex min-h-11 w-full items-center justify-center gap-2 rounded-md bg-workshop-black px-3 py-2 font-bold text-white" type="button">
          <PackageSearch className="h-5 w-5" />
          Artefakte neu berechnen
        </button>
        <div className="mt-4 flex items-center gap-2 text-sm font-semibold">
          <CheckCircle2 className="h-5 w-5 text-workshop-green" />
          {risks} Risiko-Gates geprueft
        </div>
      </div>
    </aside>
  );
}

function Footer({ project }: { project: Project }) {
  return (
    <footer className="border-t border-workshop-black/20 px-4 py-3 text-sm lg:px-6">
      Inventar: {project.tools.map((tool) => `${tool.name} (${tool.status})`).join(" / ")}
    </footer>
  );
}

function Badge({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-h-11 rounded-md border border-workshop-black/20 bg-white/70 px-3 py-2">
      <span className="block text-[11px] font-black uppercase text-workshop-black/60">{label}</span>
      <span className="font-bold">{value}</span>
    </div>
  );
}

function activePhase(tasks: ReturnType<typeof criticalPath>): string {
  return tasks.find((task) => !task.critical)?.phase ?? tasks[0]?.phase ?? "Idea";
}
