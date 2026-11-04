import type { EngineAdapter } from "./adapter";
import type { EngineResponse } from "./types";

// TODO(owner): the engine endpoint. Left unwired on purpose; nothing imports this file yet.
const ENDPOINT = "";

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

export const httpAdapter: EngineAdapter = {
  segment: (text) => post("/segment", { text }),
  rhythm: (text, mode) => post("/rhythm", { text, mode }),
  rhyme: (text) => post("/rhyme", { text }),
  normalise: (text) => post("/normalise", { text }),
  pronounce: (text) => post("/pronounce", { text }),
  retrieve: (query, method) => post("/retrieve", { query, method }),
};
