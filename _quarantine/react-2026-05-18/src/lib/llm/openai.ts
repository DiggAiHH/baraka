import { MissingLLMKeyError, parseWithRetry, type CompleteOptions, type LLMProvider } from "./provider";

const OPENAI_URL = "https://api.openai.com/v1/responses";

export class OpenAIProvider implements LLMProvider {
  readonly name = "openai";

  constructor(
    private readonly apiKey = import.meta.env.VITE_OPENAI_API_KEY,
    private readonly model = import.meta.env.VITE_OPENAI_MODEL ?? "gpt-4.1-mini",
  ) {}

  async complete<T>(options: CompleteOptions<T>): Promise<T> {
    if (!this.apiKey) {
      throw new MissingLLMKeyError(this.name);
    }

    return parseWithRetry(async (prompt) => {
      const response = await fetch(OPENAI_URL, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: this.model,
          input: prompt,
          text: { format: { type: "json_object" } },
        }),
      });
      if (!response.ok) {
        throw new Error(`OpenAI request failed: ${response.status}`);
      }
      const data = (await response.json()) as { output_text?: string };
      return JSON.parse(data.output_text ?? "{}") as unknown;
    }, options);
  }
}
