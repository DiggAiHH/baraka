import { MissingLLMKeyError, parseWithRetry, type CompleteOptions, type LLMProvider } from "./provider";

const KIMI_URL = "https://api.moonshot.ai/v1/chat/completions";

export class KimiProvider implements LLMProvider {
  readonly name = "kimi";

  constructor(
    private readonly apiKey = import.meta.env.VITE_KIMI_API_KEY,
    private readonly model = import.meta.env.VITE_KIMI_MODEL ?? "kimi-k2.6",
  ) {}

  async complete<T>(options: CompleteOptions<T>): Promise<T> {
    if (!this.apiKey) {
      throw new MissingLLMKeyError(this.name);
    }

    return parseWithRetry(async (prompt) => {
      const response = await fetch(KIMI_URL, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: this.model,
          messages: [{ role: "user", content: prompt }],
          response_format: { type: "json_object" },
        }),
      });
      if (!response.ok) {
        throw new Error(`Kimi request failed: ${response.status}`);
      }
      const data = (await response.json()) as {
        choices?: Array<{ message?: { content?: string } }>;
      };
      return JSON.parse(data.choices?.[0]?.message?.content ?? "{}") as unknown;
    }, options);
  }
}
