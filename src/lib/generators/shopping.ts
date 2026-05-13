import type { BOMItem, ShoppingItem } from "@/lib/schemas";
import { stableId } from "./ids";

export function consolidateShopping(boms: BOMItem[][]): ShoppingItem[] {
  const groups = new Map<string, ShoppingItem>();

  for (const item of boms.flat()) {
    const key = stableId(item.supplier, item.name, item.material, item.unit, item.unitPrice);
    const current = groups.get(key);
    if (current) {
      current.quantity += item.quantity;
      current.totalPrice = roundMoney(current.quantity * current.unitPrice);
      current.sourceItemIds.push(item.id);
    } else {
      groups.set(key, {
        id: stableId("shopping", key),
        supplier: item.supplier,
        name: item.name,
        material: item.material,
        quantity: item.quantity,
        unit: item.unit,
        unitPrice: item.unitPrice,
        totalPrice: item.totalPrice,
        sourceItemIds: [item.id],
      });
    }
  }

  return [...groups.values()].sort(
    (left, right) => left.supplier.localeCompare(right.supplier) || left.name.localeCompare(right.name),
  );
}

function roundMoney(value: number): number {
  return Math.round(value * 100) / 100;
}
