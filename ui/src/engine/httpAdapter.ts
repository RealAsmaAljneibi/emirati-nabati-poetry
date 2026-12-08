import type { EngineAdapter } from "./adapter";
import type { EngineResponse } from "./types";

// The local engine server (pipeline/serve_engine.py). Set VITE_ENGINE_URL, for example in ui/.env.local; empty = not connected.
const ENDPOINT: string = import.meta.env.VITE_ENGINE_URL ?? "";

async function post<T>(path: string, body: unknown): Promise<EngineResponse<T>> {
  if (!ENDPOINT) return { status: "unavailable", messageCode: "engine_not_connected" };
  try {
    const res = await fetch(`${ENDPOINT}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) return { status: "error", messageCode: `http_${res.status}` };
    return (await res.json()) as EngineResponse<T>;
  } catch {
    return { status: "error", messageCode: "network_error" };
  }
}

export const engineConfigured = ENDPOINT !== "";

export const httpAdapter: EngineAdapter = {
  segment: (text) => post("/segment", { text }),
  rhythm: (text, mode) => post("/rhythm", { text, mode }),
  rhyme: (text) => post("/rhyme", { text }),
  normalise: (text) => post("/normalise", { text }),
  pronounce: (text) => post("/pronounce", { text }),
  retrieve: (query, method) => post("/retrieve", { query, method }),
  poem: (id) => post("/poem", { id }),
  feedback: (original, model, edited) => post("/feedback", { original, model, edited }),
  example: () => post("/example", { seed: Math.floor(Math.random() * 1e9) }),
};
