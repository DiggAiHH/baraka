import type { BOMItem, CutPiece, StockSheet } from "@/lib/schemas";
import { stableId } from "./ids";

type FreeRect = {
  xMm: number;
  yMm: number;
  lengthMm: number;
  widthMm: number;
};

type SheetBin = {
  index: number;
  stock: StockSheet;
  freeRects: FreeRect[];
};

type PendingPiece = {
  bomItemId: string;
  material: string;
  lengthMm: number;
  widthMm: number;
  areaMm2: number;
  sequence: number;
};

const FIRST_SHEET_INDEX = 0;

export function generateCutList(bom: BOMItem[], stockSheets: StockSheet[]): CutPiece[] {
  const pending = bom.flatMap(expandCuttableBomItem).sort((left, right) => {
    const byArea = right.areaMm2 - left.areaMm2;
    return byArea === 0 ? left.bomItemId.localeCompare(right.bomItemId) || left.sequence - right.sequence : byArea;
  });

  const bins: SheetBin[] = [];
  const pieces: CutPiece[] = [];

  for (const pendingPiece of pending) {
    const stock = bestStockForPiece(pendingPiece, stockSheets);
    if (!stock) {
      continue;
    }

    const placement = findBestPlacement(pendingPiece, bins.filter((bin) => bin.stock.id === stock.id));
    const bin =
      placement?.bin ??
      createBin(stock, bins.filter((candidate) => candidate.stock.id === stock.id).length);
    if (!placement) {
      bins.push(bin);
    }

    const actualPlacement = placement ?? placeInRect(pendingPiece, bin.freeRects[0]);
    if (!actualPlacement) {
      continue;
    }

    bin.freeRects.splice(actualPlacement.rectIndex, 1, ...splitRect(actualPlacement.rect, actualPlacement));

    pieces.push({
      id: stableId("cut", pendingPiece.bomItemId, pendingPiece.sequence),
      bomItemId: pendingPiece.bomItemId,
      material: pendingPiece.material,
      sheetId: bin.stock.id,
      sheetIndex: bin.index,
      xMm: actualPlacement.xMm,
      yMm: actualPlacement.yMm,
      lengthMm: actualPlacement.lengthMm,
      widthMm: actualPlacement.widthMm,
      rotated: actualPlacement.rotated,
      wasteMm2: actualPlacement.rect.lengthMm * actualPlacement.rect.widthMm - pendingPiece.areaMm2,
    });
  }

  return pieces.sort((left, right) => left.id.localeCompare(right.id));
}

function expandCuttableBomItem(item: BOMItem): PendingPiece[] {
  const lengthMm = item.dimensions?.lengthMm;
  const widthMm = item.dimensions?.widthMm;
  if (!lengthMm || !widthMm || item.unit !== "pcs") {
    return [];
  }

  return Array.from({ length: item.quantity }, (_, index) => ({
    bomItemId: item.id,
    material: item.material,
    lengthMm,
    widthMm,
    areaMm2: lengthMm * widthMm,
    sequence: index + 1,
  }));
}

function bestStockForPiece(piece: PendingPiece, stockSheets: StockSheet[]): StockSheet | undefined {
  return stockSheets
    .filter((stock) => stock.material === piece.material)
    .filter((stock) => fits(piece, stock.lengthMm, stock.widthMm) || fits(piece, stock.widthMm, stock.lengthMm))
    .sort((left, right) => left.lengthMm * left.widthMm - right.lengthMm * right.widthMm)[0];
}

function createBin(stock: StockSheet, materialSheetCount: number): SheetBin {
  return {
    index: FIRST_SHEET_INDEX + materialSheetCount,
    stock,
    freeRects: [{ xMm: 0, yMm: 0, lengthMm: stock.lengthMm, widthMm: stock.widthMm }],
  };
}

function findBestPlacement(piece: PendingPiece, bins: SheetBin[]) {
  return bins
    .flatMap((bin) =>
      bin.freeRects.flatMap((rect, rectIndex) => {
        const normal = placeInRect(piece, rect, rectIndex, bin, false);
        const rotated = placeInRect(piece, rect, rectIndex, bin, true);
        return [normal, rotated].filter((placement) => placement !== undefined);
      }),
    )
    .sort((left, right) => left.wasteMm2 - right.wasteMm2)[0];
}

function placeInRect(
  piece: PendingPiece,
  rect: FreeRect,
  rectIndex = 0,
  bin?: SheetBin,
  rotated = false,
) {
  const lengthMm = rotated ? piece.widthMm : piece.lengthMm;
  const widthMm = rotated ? piece.lengthMm : piece.widthMm;
  if (!fits({ lengthMm, widthMm }, rect.lengthMm, rect.widthMm)) {
    return undefined;
  }

  return {
    bin,
    rect,
    rectIndex,
    xMm: rect.xMm,
    yMm: rect.yMm,
    lengthMm,
    widthMm,
    rotated,
    wasteMm2: rect.lengthMm * rect.widthMm - piece.areaMm2,
  };
}

function splitRect(
  rect: FreeRect,
  placement: { lengthMm: number; widthMm: number; xMm: number; yMm: number },
): FreeRect[] {
  const rightLength = rect.lengthMm - placement.lengthMm;
  const bottomWidth = rect.widthMm - placement.widthMm;
  const rects: FreeRect[] = [];

  if (rightLength > 0) {
    rects.push({
      xMm: placement.xMm + placement.lengthMm,
      yMm: placement.yMm,
      lengthMm: rightLength,
      widthMm: placement.widthMm,
    });
  }

  if (bottomWidth > 0) {
    rects.push({
      xMm: placement.xMm,
      yMm: placement.yMm + placement.widthMm,
      lengthMm: rect.lengthMm,
      widthMm: bottomWidth,
    });
  }

  return rects.sort((left, right) => right.lengthMm * right.widthMm - left.lengthMm * left.widthMm);
}

function fits(piece: { lengthMm: number; widthMm: number }, lengthMm: number, widthMm: number): boolean {
  return piece.lengthMm <= lengthMm && piece.widthMm <= widthMm;
}
