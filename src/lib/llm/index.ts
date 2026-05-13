import { KimiProvider } from "./kimi";
import { OpenAIProvider } from "./openai";
import type { LLMProvider } from "./provider";

export function createLLMProvider(): LLMProvider {
  const provider = import.meta.env.VITE_LLM_PROVIDER;
  return provider === "kimi" ? new KimiProvider() : new OpenAIProvider();
}

export type { CompleteOptions, LLMProvider } from "./provider";
export { KimiProvider, OpenAIProvider };
