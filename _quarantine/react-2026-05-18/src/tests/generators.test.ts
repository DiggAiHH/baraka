import { describe, expect, it } from "vitest";
import {
  assessRisks,
  consolidateShopping,
  criticalPath,
  generateBOM,
  generateCutList,
  generateWBS,
} from "@/lib/generators";
import {
  BOMItemSchema,
  CutPieceSchema,
  RiskSchema,
  ShoppingItemSchema,
  TaskSchema,
} from "@/lib/schemas";
import { stockSheets, workshopProject } from "./fixtures";

describe("generators", () => {
  it("generates stable WBS tasks with required phases", () => {
    const first = generateWBS(workshopProject);
    const second = generateWBS(workshopProject);

    expect(first).toEqual(second);
    expect(first.map((task) => task.phase)).toEqual(["Idea", "Plan", "Source", "Build", "Test", "Handover"]);
    first.forEach((task) => expect(TaskSchema.parse(task)).toEqual(task));
  });

  it("generates one BOM item per component without duplicates", () => {
    const bom = generateBOM(workshopProject);

    expect(bom).toHaveLength(workshopProject.components.length);
    expect(new Set(bom.map((item) => item.id)).size).toBe(bom.length);
    bom.forEach((item) => expect(BOMItemSchema.parse(item)).toEqual(item));
  });

  it("optimizes cut pieces using available stock sheets", () => {
    const bom = generateBOM(workshopProject);
    const cutList = generateCutList(bom, stockSheets);

    expect(cutList).toHaveLength(6);
    expect(cutList.every((piece) => piece.sheetId === "multiplex-2500x1250")).toBe(true);
    cutList.forEach((piece) => expect(CutPieceSchema.parse(piece)).toEqual(piece));
  });

  it("consolidates shopping by supplier, material, name, and unit", () => {
    const bom = generateBOM(workshopProject);
    const shopping = consolidateShopping([bom, bom]);
    const shelfLine = shopping.find((item) => item.name === "Regalboden");

    expect(shelfLine?.quantity).toBe(8);
    expect(shopping).toHaveLength(3);
    shopping.forEach((item) => expect(ShoppingItemSchema.parse(item)).toEqual(item));
  });

  it("marks the critical path across task dependencies", () => {
    const tasks = generateWBS(workshopProject);
    const marked = criticalPath(tasks);

    expect(marked.filter((task) => task.critical).map((task) => task.id)).toEqual(
      marked.map((task) => task.id),
    );
    expect(marked.at(-1)?.endDay).toBe(10);
  });

  it("assesses regional risk gates from project facts", () => {
    const risks = assessRisks({
      ...workshopProject,
      type: "electrical",
      description: `${workshopProject.description} Steckdose nahe Wasseranschluss tragende Wand`,
    });

    expect(risks.map((risk) => risk.category)).toEqual(
      expect.arrayContaining(["electrical", "water", "structural"]),
    );
    risks.forEach((risk) => expect(RiskSchema.parse(risk)).toEqual(risk));
  });
});
