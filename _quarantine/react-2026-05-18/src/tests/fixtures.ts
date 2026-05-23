import type { Project, StockSheet } from "@/lib/schemas";

export const workshopProject: Project = {
  id: "demo-workshop-shelf",
  name: "Werkstatt-Regalsystem",
  type: "furniture",
  region: "DE",
  description: "Stabiles Regalsystem aus Multiplexplatten fuer die Werkstattwand.",
  startDate: "2026-06-01",
  budget: 650,
  tags: ["werkstatt", "holz"],
  dimensions: { lengthMm: 2400, widthMm: 500, thicknessMm: 18 },
  components: [
    {
      id: "side-panel",
      name: "Seitenteil",
      material: "Birke Multiplex 18mm",
      quantity: 2,
      unit: "pcs",
      dimensions: { lengthMm: 2000, widthMm: 500, thicknessMm: 18 },
      supplier: "Bauhaus",
      unitPrice: 38,
      tags: ["sheet-good"],
    },
    {
      id: "shelf",
      name: "Regalboden",
      material: "Birke Multiplex 18mm",
      quantity: 4,
      unit: "pcs",
      dimensions: { lengthMm: 1160, widthMm: 500, thicknessMm: 18 },
      supplier: "Bauhaus",
      unitPrice: 26,
      tags: ["sheet-good"],
    },
    {
      id: "screws",
      name: "Spanplattenschrauben 5x60",
      material: "Stahl verzinkt",
      quantity: 1,
      unit: "set",
      supplier: "Hornbach",
      unitPrice: 12,
      tags: ["fastener"],
    },
  ],
  workSteps: [
    { id: "measure", title: "Aufmass nehmen", phase: "Idea", durationDays: 1, dependsOn: [], materials: [] },
    { id: "cut", title: "Platten zuschneiden", phase: "Build", durationDays: 2, dependsOn: ["measure"], materials: ["side-panel", "shelf"] },
    { id: "assemble", title: "Regal montieren", phase: "Build", durationDays: 2, dependsOn: ["cut"], materials: ["screws"] },
    { id: "handover", title: "Belastung testen", phase: "Test", durationDays: 1, dependsOn: ["assemble"], materials: [] },
  ],
  tools: [
    { id: "track-saw", name: "Fuehrungssaege", status: "available" },
    { id: "clamps", name: "Zwingen", status: "buy", supplier: "Bauhaus", estimatedPrice: 35 },
  ],
  lessons: [],
};

export const stockSheets: StockSheet[] = [
  {
    id: "multiplex-2500x1250",
    material: "Birke Multiplex 18mm",
    lengthMm: 2500,
    widthMm: 1250,
    thicknessMm: 18,
    supplier: "Bauhaus",
    unitPrice: 94,
  },
];
