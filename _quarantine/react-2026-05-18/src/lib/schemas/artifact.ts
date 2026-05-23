import { z } from "zod";

export const ProjectTypeSchema = z.enum([
  "furniture",
  "renovation",
  "electrical",
  "garden",
  "smart-home",
]);

export const RegionSchema = z.enum(["DE", "AT", "CH"]);

export const ProjectPhaseSchema = z.enum(["Idea", "Plan", "Source", "Build", "Test", "Handover"]);

export const PurchaseStatusSchema = z.enum(["open", "ordered", "delivered", "installed"]);

export const UnitSchema = z.enum(["pcs", "m", "m2", "m3", "kg", "l", "set", "hour"]);

export const DimensionSchema = z.object({
  lengthMm: z.number().positive().optional(),
  widthMm: z.number().positive().optional(),
  thicknessMm: z.number().positive().optional(),
});

export const MaterialComponentSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  material: z.string().min(1),
  quantity: z.number().positive(),
  unit: UnitSchema,
  dimensions: DimensionSchema.optional(),
  supplier: z.string().min(1).optional(),
  unitPrice: z.number().nonnegative().optional(),
  tags: z.array(z.string()).default([]),
});

export const WorkStepSchema = z.object({
  id: z.string().min(1),
  title: z.string().min(1),
  phase: ProjectPhaseSchema,
  durationDays: z.number().int().positive(),
  dependsOn: z.array(z.string()).default([]),
  materials: z.array(z.string()).default([]),
});

export const ToolSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  status: z.enum(["available", "missing", "buy"]),
  supplier: z.string().min(1).optional(),
  estimatedPrice: z.number().nonnegative().optional(),
});

export const LessonSchema = z.object({
  id: z.string().min(1),
  projectId: z.string().min(1),
  title: z.string().min(1),
  body: z.string().min(1),
  tags: z.array(z.string()).default([]),
  createdAt: z.string().min(1),
});

export const ProjectSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  type: ProjectTypeSchema,
  region: RegionSchema,
  description: z.string().min(1),
  startDate: z.string().min(1),
  budget: z.number().nonnegative(),
  tags: z.array(z.string()).default([]),
  dimensions: DimensionSchema.optional(),
  components: z.array(MaterialComponentSchema).default([]),
  workSteps: z.array(WorkStepSchema).default([]),
  tools: z.array(ToolSchema).default([]),
  lessons: z.array(LessonSchema).default([]),
});

export const BOMItemSchema = z.object({
  id: z.string().min(1),
  projectId: z.string().min(1),
  componentId: z.string().min(1),
  name: z.string().min(1),
  material: z.string().min(1),
  quantity: z.number().positive(),
  unit: UnitSchema,
  dimensions: DimensionSchema.optional(),
  supplier: z.string().min(1),
  unitPrice: z.number().nonnegative(),
  totalPrice: z.number().nonnegative(),
  status: PurchaseStatusSchema,
});

export const StockSheetSchema = z.object({
  id: z.string().min(1),
  material: z.string().min(1),
  lengthMm: z.number().positive(),
  widthMm: z.number().positive(),
  thicknessMm: z.number().positive().optional(),
  supplier: z.string().min(1).optional(),
  unitPrice: z.number().nonnegative().optional(),
});

export const CutPieceSchema = z.object({
  id: z.string().min(1),
  bomItemId: z.string().min(1),
  material: z.string().min(1),
  sheetId: z.string().min(1),
  sheetIndex: z.number().int().nonnegative(),
  xMm: z.number().nonnegative(),
  yMm: z.number().nonnegative(),
  lengthMm: z.number().positive(),
  widthMm: z.number().positive(),
  rotated: z.boolean(),
  wasteMm2: z.number().nonnegative(),
});

export const ShoppingItemSchema = z.object({
  id: z.string().min(1),
  supplier: z.string().min(1),
  name: z.string().min(1),
  material: z.string().min(1),
  quantity: z.number().positive(),
  unit: UnitSchema,
  unitPrice: z.number().nonnegative(),
  totalPrice: z.number().nonnegative(),
  sourceItemIds: z.array(z.string()).min(1),
});

export const TaskSchema = z.object({
  id: z.string().min(1),
  projectId: z.string().min(1),
  title: z.string().min(1),
  phase: ProjectPhaseSchema,
  durationDays: z.number().int().positive(),
  dependsOn: z.array(z.string()).default([]),
  startDay: z.number().int().nonnegative().optional(),
  endDay: z.number().int().positive().optional(),
  critical: z.boolean().default(false),
});

export const RiskSchema = z.object({
  id: z.string().min(1),
  projectId: z.string().min(1),
  category: z.enum(["structural", "fire", "electrical", "water", "authority", "safety"]),
  severity: z.enum(["low", "medium", "high", "critical"]),
  title: z.string().min(1),
  mitigation: z.string().min(1),
  source: z.string().min(1),
});

export type Project = z.infer<typeof ProjectSchema>;
export type BOMItem = z.infer<typeof BOMItemSchema>;
export type CutPiece = z.infer<typeof CutPieceSchema>;
export type ShoppingItem = z.infer<typeof ShoppingItemSchema>;
export type Task = z.infer<typeof TaskSchema>;
export type Risk = z.infer<typeof RiskSchema>;
export type Tool = z.infer<typeof ToolSchema>;
export type Lesson = z.infer<typeof LessonSchema>;
export type StockSheet = z.infer<typeof StockSheetSchema>;
