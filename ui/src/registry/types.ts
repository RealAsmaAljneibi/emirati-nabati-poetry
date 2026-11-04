export type Gate = "poet" | "enthusiast" | "curation";

export type Status =
  | "phase1" // live in Nov 2026
  | "owner_call" // the owner decides; not built yet
  | "capstone" // Phase 2 (by Apr 2027)
  | "later"; // deprioritised

export type EngineId =
  | "rhythm"
  | "rhyme"
  | "rhythm_rhyme"
  | "segment"
  | "normalise"
  | "pronounce"
  | "retrieve"
  | "lexicon"
  | "similarity"
  | "audio"
  | "none";

export interface Segment {
  id: string;
  nameAr: string;
  nameEn: string;
  gate: Gate;
  bucketIds: string[]; // display order on the segment screen
  icon: "feather" | "headphones" | "school" | "sparkles" | "archive" | "scale";
}

export type BucketIcon =
  | "scale" | "type" | "search" | "book-open" | "mic" | "graduation-cap" | "fingerprint" | "archive" | "gavel";

export interface Bucket {
  id: string;
  nameAr: string;
  nameEn: string;
  questionAr: string;
  questionEn: string;
  icon: BucketIcon;
}

export interface Feature {
  id: string;
  bucketId: string;
  audience: string[]; // segment ids that see this feature
  nameEn: string;
  nameAr: string;
  descriptionAr: string;
  descriptionEn: string;
  status: Status;
  openDecision?: boolean;
  engineId: EngineId;
  mode?: string;
  kind: "tool" | "setting";
  ethicsNoteAr?: string;
  ethicsNoteEn?: string;
  locked?: boolean; // needs curator sign-in
}

/** What the workspace renders for a feature. */
export type FeatureView = "workspace" | "locked_gate" | "later_phase";
