const NON_KEY_CHARS = /[^a-z0-9]+/g;
const EDGE_DASHES = /^-|-$/g;

export function stableId(...parts: Array<number | string | undefined>): string {
  return parts
    .filter((part): part is number | string => part !== undefined && `${part}`.length > 0)
    .map((part) => `${part}`.trim().toLowerCase().replace(NON_KEY_CHARS, "-").replace(EDGE_DASHES, ""))
    .filter(Boolean)
    .join("-");
}
