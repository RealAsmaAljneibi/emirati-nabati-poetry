import type { EngineAdapter } from "./adapter";

const notConnected = async () => ({ status: "unavailable" as const, messageCode: "engine_not_connected" });

/** Never invents spans, words, poets or results: every call says the engine is not connected. */
export const mockAdapter: EngineAdapter = {
  segment: notConnected,
  rhythm: notConnected,
  rhyme: notConnected,
  normalise: notConnected,
  pronounce: notConnected,
  retrieve: notConnected,
  poem: notConnected,
  feedback: notConnected,
  example: notConnected,
};
