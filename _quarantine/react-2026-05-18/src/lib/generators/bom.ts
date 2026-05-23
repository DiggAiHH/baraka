import type { BOMItem, Project } from "@/lib/schemas";
import { stableId } from "./ids";

const DEFAULT_SUPPLIER = "TBD";
const DEFAULT_UNIT_PRICE = 0;

export function generateBOM(project: Project): BOMItem[] {
  return project.components
    .map((component) => {
      const unitPrice = component.unitPrice ?? DEFAULT_UNIT_PRICE;
      return {
        id: stableId(project.id, "bom", component.id),
        projectId: project.id,
        componentId: component.id,
        name: component.name,
        material: component.material,
        quantity: component.quantity,
        unit: component.unit,
        dimensions: component.dimensions,
        supplier: component.supplier ?? DEFAULT_SUPPLIER,
        unitPrice,
        totalPrice: roundMoney(component.quantity * unitPrice),
        status: "open" as const,
      };
    })
    .sort((left, right) => left.id.localeCompare(right.id));
}

function roundMoney(value: number): number {
  return Math.round(value * 100) / 100;
}
