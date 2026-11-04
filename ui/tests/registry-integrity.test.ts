import { describe, expect, it } from "vitest";
import { BUCKETS } from "../src/registry/buckets";
import { FEATURES } from "../src/registry/features";
import { SEGMENTS } from "../src/registry/segments";
import {
  bucketLocked, bucketStatus, liveCount, resolveFeatureView, settingsFor, visibleBuckets, visibleFeatures,
} from "../src/registry/selectors";

const PHASE1 = [
  "rhythm-consistency", "hemistich-pattern", "rhyme-checker", "pre-revision", // b1
  "transcription-check", // b1 (s5)
  "verse-segmentation", "orthography-guide", "pronunciation", // b2
  "fragment-search", // b3
  "version-detector", // b7
];
const PER_BUCKET: Record<string, number> = { b1: 13, b2: 3, b3: 8, b4: 6, b5: 10, b6: 12, b7: 9, b8: 8, b9: 5 };
// Spec §4.2 plus b3 for s1 (owner approved fragment-search for s1), in display order (b8 for s1 holds only a `later` feature, so it shows only with the toggle).
const VISIBLE: Record<string, string[]> = {
  s1: ["b1", "b2", "b3", "b4", "b7"], s2: ["b3", "b4", "b5"], s3: ["b6", "b3", "b1", "b5", "b8"],
  s4: ["b6", "b1", "b4", "b3"], s5: ["b2", "b1", "b8", "b7", "b5"], s6: ["b9", "b7", "b1"],
};

describe("registry integrity", () => {
  it("has 6 segments, 9 buckets and 74 features with the exact per-bucket counts", () => {
    expect(SEGMENTS).toHaveLength(6);
    expect(BUCKETS).toHaveLength(9);
    expect(FEATURES).toHaveLength(74);
    for (const [b, n] of Object.entries(PER_BUCKET)) expect(FEATURES.filter((f) => f.bucketId === b), b).toHaveLength(n);
  });

  it("has unique ids; each feature sits in one existing bucket and names existing segments", () => {
    expect(new Set(FEATURES.map((f) => f.id)).size).toBe(FEATURES.length);
    const buckets = new Set(BUCKETS.map((b) => b.id));
    const segs = new Set(SEGMENTS.map((s) => s.id));
    for (const f of FEATURES) {
      expect(buckets.has(f.bucketId), f.id).toBe(true);
      expect(f.audience.length, f.id).toBeGreaterThan(0);
      for (const s of f.audience) expect(segs.has(s), f.id).toBe(true);
    }
  });

  it("gives every feature a status, an engineId, both names and both descriptions", () => {
    for (const f of FEATURES) {
      expect(f.status, f.id).toBeTruthy();
      expect(f.engineId, f.id).toBeTruthy();
      for (const v of [f.nameAr, f.nameEn, f.descriptionAr, f.descriptionEn]) expect(v.length, f.id).toBeGreaterThan(0);
    }
  });

  it("has exactly the 10 phase1 ids, each with a real engine", () => {
    const live = FEATURES.filter((f) => f.status === "phase1");
    expect(live.map((f) => f.id).sort()).toEqual([...PHASE1].sort());
    for (const f of live) expect(f.engineId, f.id).not.toBe("none");
    expect(FEATURES.find((f) => f.id === "version-detector")).toMatchObject({ engineId: "retrieve", mode: "duplicates", audience: ["s5", "s1"] });
    expect(FEATURES.find((f) => f.id === "fragment-search")!.audience).toEqual(["s1", "s2", "s3", "s4"]);
    expect(FEATURES.find((f) => f.id === "rare-word")!.status).toBe("owner_call");
  });

  it("never renders the working view for a non-phase1 feature", () => {
    for (const f of FEATURES) {
      if (f.status === "phase1") expect(resolveFeatureView(f), f.id).toBe("workspace");
      else expect(["later_phase", "locked_gate"], f.id).toContain(resolveFeatureView(f));
    }
  });

  it("shows each segment exactly the buckets of spec §4.2", () => {
    for (const s of SEGMENTS) {
      expect(visibleBuckets(s.id, false).map((b) => b.id), s.id).toEqual(VISIBLE[s.id]);
      // every bucket with a feature for this segment is listed on the segment, and nothing else is
      const fromAudience = new Set(FEATURES.filter((f) => f.kind === "tool" && f.audience.includes(s.id)).map((f) => f.bucketId));
      expect([...fromAudience].sort(), s.id).toEqual([...s.bucketIds].sort());
    }
    expect(visibleBuckets("s1", true).map((b) => b.id)).toEqual(["b1", "b2", "b3", "b4", "b7", "b8"]);
  });

  it("puts phase1 tabs first and hides `later` unless asked", () => {
    for (const s of SEGMENTS) for (const b of BUCKETS) {
      const tabs = visibleFeatures(s.id, b.id, false);
      expect(tabs.every((f) => f.status !== "later")).toBe(true);
      const firstOther = tabs.findIndex((f) => f.status !== "phase1");
      if (firstOther >= 0) expect(tabs.slice(firstOther).every((f) => f.status !== "phase1")).toBe(true);
    }
    expect(visibleFeatures("s1", "b8", false)).toEqual([]);
    expect(visibleFeatures("s1", "b8", true).map((f) => f.id)).toEqual(["poem-registry"]);
  });

  it("derives bucket badges and locks, and counts live features", () => {
    expect(bucketStatus(visibleFeatures("s1", "b1", false))).toBe("phase1");
    expect(bucketStatus(visibleFeatures("s1", "b4", false))).toBe("owner_call");
    expect(bucketStatus(visibleFeatures("s6", "b9", false))).toBe("capstone");
    expect(bucketLocked(visibleFeatures("s6", "b9", false))).toBe(true);
    expect(bucketLocked(visibleFeatures("s5", "b8", false))).toBe(false);
    expect(["s1", "s2", "s3", "s4", "s5", "s6"].map(liveCount)).toEqual([9, 1, 1, 1, 6, 0]);
  });

  it("makes safe-filter a setting, not a tab", () => {
    expect(settingsFor("s4").map((f) => f.id)).toEqual(["safe-filter"]);
    expect(visibleFeatures("s4", "b6", true).some((f) => f.id === "safe-filter")).toBe(false);
  });

  it("leaves expert-corrections unlocked and locks all of b9", () => {
    expect(FEATURES.find((f) => f.id === "expert-corrections")!.locked).toBeFalsy();
    expect(FEATURES.filter((f) => f.bucketId === "b9").every((f) => f.locked)).toBe(true);
  });
});
