import type { EngineAdapter } from "../engine/adapter";
import type { AnyResult, EngineResponse, RetrieveMethod, SegmentResult } from "../engine/types";
import type { Feature } from "../registry/types";

export type RunOutcome =
  | { status: "ok"; result: AnyResult; segment: SegmentResult | null }
  | { status: "unavailable" | "error"; messageCode: string };

const failure = (r: Exclude<EngineResponse<unknown>, { status: "ok" }>): RunOutcome => ({
  status: r.status,
  messageCode: r.messageCode,
});

/** Calls only the engine adapter; the UI never computes rhythm or rhyme itself. */
export async function runFeature(
  engine: EngineAdapter,
  tool: Feature,
  text: string,
  searchMethod: RetrieveMethod,
): Promise<RunOutcome> {
  switch (tool.engineId) {
    case "retrieve": {
      const r = await engine.retrieve(text, tool.mode === "duplicates" ? "duplicates" : searchMethod);
      return r.status === "ok" ? { status: "ok", result: { kind: "retrieve", data: r.data }, segment: null } : failure(r);
    }
    case "normalise": {
      const r = await engine.normalise(text);
      return r.status === "ok" ? { status: "ok", result: { kind: "normalise", data: r.data }, segment: null } : failure(r);
    }
    case "pronounce": {
      const r = await engine.pronounce(text);
      return r.status === "ok" ? { status: "ok", result: { kind: "pronounce", data: r.data }, segment: null } : failure(r);
    }
    case "segment": {
      const r = await engine.segment(text);
      return r.status === "ok" ? { status: "ok", result: { kind: "segment", data: r.data }, segment: r.data } : failure(r);
    }
    case "rhythm":
    case "rhyme":
    case "rhythm_rhyme": {
      const seg = await engine.segment(text);
      if (seg.status !== "ok") return failure(seg);
      if (tool.engineId === "rhythm") {
        const r = await engine.rhythm(text, tool.mode ?? "full");
        return r.status === "ok"
          ? { status: "ok", result: { kind: "rhythm", data: r.data }, segment: seg.data }
          : failure(r);
      }
      if (tool.engineId === "rhyme") {
        const r = await engine.rhyme(text);
        return r.status === "ok"
          ? { status: "ok", result: { kind: "rhyme", data: r.data }, segment: seg.data }
          : failure(r);
      }
      const [rh, ry] = await Promise.all([engine.rhythm(text, tool.mode ?? "combined"), engine.rhyme(text)]);
      if (rh.status !== "ok") return failure(rh);
      if (ry.status !== "ok") return failure(ry);
      return { status: "ok", result: { kind: "rhythm_rhyme", rhythm: rh.data, rhyme: ry.data }, segment: seg.data };
    }
    default:
      return { status: "unavailable", messageCode: "engine_not_connected" };
  }
}
