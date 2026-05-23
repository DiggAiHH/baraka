/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_LLM_PROVIDER?: "openai" | "kimi";
  readonly VITE_OPENAI_API_KEY?: string;
  readonly VITE_OPENAI_MODEL?: string;
  readonly VITE_KIMI_API_KEY?: string;
  readonly VITE_KIMI_MODEL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
