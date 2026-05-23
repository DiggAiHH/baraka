import type { z } from "zod";

export type CompleteOptions<T> = {
  prompt: string;
  schema: z.ZodType<T>;
  retries?: number;
};

export interface LLMProvider {
  readonly name: string;
  complete<T>(options: CompleteOptions<T>): Promise<T>;
}

export class MissingLLMKeyError extends Error {
  constructor(provider: string) {
    super(`${provider} API key is not configured`);
  }
}

export async function parseWithRetry<T>(
  run: (prompt: string) => Promise<unknown>,
  options: CompleteOptions<T>,
): Promise<T> {
  const attempts = options.retries ?? 2;
  let lastError: unknown;

  for (let attempt = 0; attempt <= attempts; attempt += 1) {
    try {
      const output = await run(
        `${options.prompt}\n\nReturn only JSON that matches this schema shape. Attempt ${attempt + 1}.`,
      );
      return options.schema.parse(output);
    } catch (error) {
      lastError = error;
    }
  }

  throw lastError instanceof Error ? lastError : new Error("LLM schema validation failed");
}
