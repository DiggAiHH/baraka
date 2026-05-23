import type { Project, Risk } from "@/lib/schemas";
import { stableId } from "./ids";

type RiskRule = {
  category: Risk["category"];
  severity: Risk["severity"];
  matches: (project: Project, haystack: string) => boolean;
  title: string;
  mitigation: string;
  source: string;
};

const RULES: RiskRule[] = [
  {
    category: "structural",
    severity: "critical",
    matches: (_project, haystack) => /tragend|statik|durchbruch|last|anker/.test(haystack),
    title: "Statik oder tragende Bauteile pruefen",
    mitigation: "Vor Ausfuehrung Fachplanung oder statische Freigabe einholen.",
    source: "DE/AT/CH: Landesbauordnungen und lokale Bauvorschriften zu tragenden Bauteilen",
  },
  {
    category: "fire",
    severity: "high",
    matches: (_project, haystack) => /brandschutz|feuer|kamin|ofen|fluchtweg/.test(haystack),
    title: "Brandschutz-Gate erforderlich",
    mitigation: "Abstaende, Materialklasse und Fluchtwege vor Materialkauf pruefen.",
    source: "DE/AT/CH: Brandschutzvorschriften, Feuerungsverordnungen und OIB/VKF-Richtlinien",
  },
  {
    category: "electrical",
    severity: "critical",
    matches: (project, haystack) => project.type === "electrical" || /strom|elektrik|steckdose|230v|leitung/.test(haystack),
    title: "Elektroarbeiten nur fachgerecht freigeben",
    mitigation: "Anschluss, Schutzleiter, FI/RCD und Normkonformitaet durch Elektrofachkraft pruefen lassen.",
    source: "DE/AT/CH: DIN VDE / OVE / NIN Regeln fuer elektrische Anlagen",
  },
  {
    category: "water",
    severity: "high",
    matches: (_project, haystack) => /wasser|abfluss|zulauf|heizung|sanitaer/.test(haystack),
    title: "Wasser- und Feuchteschadenrisiko pruefen",
    mitigation: "Absperrung, Dichtheitsprobe und geeignete Feuchteschutzmaterialien einplanen.",
    source: "DE/AT/CH: Trinkwasser-, Heizungs- und Gebaeudeversicherungsanforderungen",
  },
  {
    category: "authority",
    severity: "medium",
    matches: (_project, haystack) => /fassade|aussen|gartenhaus|genehmigung|balkon|grenze/.test(haystack),
    title: "Behoerden- oder Nachbarschaftsgate klaeren",
    mitigation: "Lokale Genehmigungspflichten, Abstandsregeln und Eigentuemergemeinschaft vor Start klaeren.",
    source: "DE/AT/CH: Kommune/Kanton/Gemeinde, Bebauungsplan und Hausordnung",
  },
];

export function assessRisks(project: Project): Risk[] {
  const haystack = [
    project.name,
    project.description,
    project.type,
    project.tags.join(" "),
    project.components.map((component) => `${component.name} ${component.material} ${component.tags.join(" ")}`).join(" "),
  ]
    .join(" ")
    .toLowerCase();

  const matched = RULES.filter((rule) => rule.matches(project, haystack)).map((rule) => ({
    id: stableId(project.id, "risk", rule.category, rule.title),
    projectId: project.id,
    category: rule.category,
    severity: rule.severity,
    title: rule.title,
    mitigation: rule.mitigation,
    source: rule.source,
  }));

  if (matched.length > 0) {
    return matched.sort((left, right) => left.category.localeCompare(right.category));
  }

  return [
    {
      id: stableId(project.id, "risk", "safety", "basischeck"),
      projectId: project.id,
      category: "safety",
      severity: "low",
      title: "Basis-Sicherheitscheck",
      mitigation: "PSA, Staubschutz, sichere Fixierung und Werkzeugzustand vor Baubeginn pruefen.",
      source: "Allgemeine Arbeitsschutzpraxis fuer DIY-Projekte",
    },
  ];
}
