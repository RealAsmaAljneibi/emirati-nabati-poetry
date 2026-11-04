import { BUCKETS } from "./buckets";
import { FEATURES } from "./features";
import { SEGMENTS } from "./segments";
import type { Bucket, Feature, FeatureView, Segment, Status } from "./types";

/** Most advanced first: used to derive a bucket's badge. */
export const STATUS_ORDER: Status[] = ["phase1", "owner_call", "capstone", "later"];

export const getSegment = (id: string): Segment | undefined => SEGMENTS.find((s) => s.id === id);
export const getBucket = (id: string): Bucket | undefined => BUCKETS.find((b) => b.id === id);
export const getFeature = (id: string): Feature | undefined => FEATURES.find((f) => f.id === id);

/** Tabs a segment sees in a bucket: phase1 first, otherwise registry order. `later` only when asked for. */
export function visibleFeatures(segmentId: string, bucketId: string, showLater: boolean): Feature[] {
  const mine = FEATURES.filter(
    (f) => f.bucketId === bucketId && f.kind === "tool" && f.audience.includes(segmentId) && (showLater || f.status !== "later"),
  );
  return [...mine.filter((f) => f.status === "phase1"), ...mine.filter((f) => f.status !== "phase1")];
}

/** Buckets on a segment screen, in the segment's order. A bucket with only `later` features is hidden by default. */
export function visibleBuckets(segmentId: string, showLater: boolean): Bucket[] {
  const segment = getSegment(segmentId);
  if (!segment) return [];
  return segment.bucketIds
    .map((id) => getBucket(id)!)
    .filter((b) => visibleFeatures(segmentId, b.id, showLater).length > 0);
}

/** Derived, never stored: phase1 if any feature is live, else the most advanced status among the visible ones. */
export function bucketStatus(features: Feature[]): Status | null {
  return STATUS_ORDER.find((s) => features.some((f) => f.status === s)) ?? null;
}

/** Lock icon only when every visible feature is locked. */
export const bucketLocked = (features: Feature[]): boolean => features.length > 0 && features.every((f) => f.locked);

export const liveFeatures = (features: Feature[]): Feature[] => features.filter((f) => f.status === "phase1");

/** Settings (kind "setting") a segment sees on its own screen. */
export const settingsFor = (segmentId: string): Feature[] =>
  FEATURES.filter((f) => f.kind === "setting" && f.audience.includes(segmentId));

/** Number of live tool features the segment sees across all buckets. */
export const liveCount = (segmentId: string): number =>
  FEATURES.filter((f) => f.kind === "tool" && f.status === "phase1" && f.audience.includes(segmentId)).length;

export const defaultFeature = (features: Feature[]): Feature | undefined => features[0]; // phase1 first by construction

/** Only phase1 features open the working view; locked ones meet the gate first. */
export function resolveFeatureView(feature: Feature): FeatureView {
  if (feature.locked) return "locked_gate";
  if (feature.status === "phase1") return "workspace";
  return "later_phase";
}
