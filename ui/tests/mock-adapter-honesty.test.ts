import { describe, expect, it } from "vitest";
import { mockAdapter } from "../src/engine/mockAdapter";

describe("mock adapter honesty", () => {
  const calls = {
    segment: () => mockAdapter.segment("x"),
    rhythm: () => mockAdapter.rhythm("x", "full"),
    rhyme: () => mockAdapter.rhyme("x"),
    normalise: () => mockAdapter.normalise("x"),
    pronounce: () => mockAdapter.pronounce("x"),
    retrieve: () => mockAdapter.retrieve("x", "both"),
  };
  for (const [name, call] of Object.entries(calls)) {
    it(`${name} returns unavailable with no data`, async () => {
      const r = await call();
      expect(r).toEqual({ status: "unavailable", messageCode: "engine_not_connected" });
    });
  }
});
