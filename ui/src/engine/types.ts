// Offsets are into the ORIGINAL text exactly as typed or pasted.
// Arabic diacritics are separate code units: never strip or normalise the editor text before mapping spans.
export type CharSpan = { start: number; end: number };

export type Flag =
  | "possible_ocr_noise"
  | "segmentation_uncertain"
  | "sung_vs_written"
  | "low_confidence"
  | "input_too_long";

export type EngineResponse<T> =
  | { status: "ok"; data: T; engineVersion: string }
  | { status: "unavailable" | "error"; messageCode: string };

export interface Hemistich {
  id: string;
  side: "sadr" | "ajuz";
  span: CharSpan;
}

export interface SegmentResult {
  abyat: { index: number; span: CharSpan; sadr: Hemistich; ajuz: Hemistich | null }[];
  flags: Flag[];
}

export interface RhythmResult {
  pattern: "A" | "B" | "undetermined";
  rhythmName?: string | null; // the named rhythm form the engine matched, when there is one
  referenceHemistichIds: string[];
  hemistichs: {
    id: string;
    span: CharSpan;
    letterStates?: string; // engine-provided only
    consistent: boolean | null;
  }[];
  kasr: {
    hemistichId: string;
    span: CharSpan;
    departsFromReferenceId: string;
    confidence?: number; // absent for the deterministic scan
    noteCode: string;
  }[];
  flags: Flag[];
}

export interface RhymeResult {
  rawi: { span: CharSpan } | null;
  perBayt: { baytIndex: number; rawiSpan: CharSpan | null; consistent: boolean | null }[];
  doubleRhymed: boolean | null;
  flags: Flag[];
}

export interface NormaliseResult {
  normalisedText: string;
  edits: { span: CharSpan; from: string; to: string; ruleId: string }[];
}

export interface PronounceResult {
  orthographic: string; // الكتابة الإملائية
  phonetic: string; // الكتابة الصوتية, as pronounced in Emirati dialect
  edits: { span: CharSpan; ruleId: string }[];
}

/** "duplicates" takes a whole poem and returns near-duplicate and variant texts as evidence, never a verdict. */
export type RetrieveMethod = "bm25" | "embedding" | "both" | "duplicates";

export interface RetrieveResult {
  hits: {
    corpusId: string;
    poet: string;
    sourceId: string;
    score: number;
    method: "bm25" | "embedding" | "rule";
    matchedSpan?: CharSpan;
    /** Poem card, filled by the local engine: title, first verse line, linked poems and the book's story fields. */
    title?: string;
    sourceRef?: string;
    nAbyat?: number;
    firstBayt?: [string, string | null] | null;
    related?: RelatedPoem[];
    story?: PoemStory;
  }[];
}

export interface RelatedPoem {
  corpusId: string;
  title: string;
  poet: string;
  /** replies_to, emulates, follows_up; with "_by" when the other poem points at this one; same_exchange for one thread. */
  relation: string;
}

export interface PoemStory {
  exchange_type?: string;
  relationship?: string;
  addressee?: string;
  section?: string;
}

export interface PoemResult {
  corpusId: string;
  poet: string;
  title: string;
  sourceRef: string;
  nAbyat: number;
  related: RelatedPoem[];
  story: PoemStory;
  abyat: [string, string | null][];
}

/** Reserved shape for explanations that will arrive from the backend. */
export interface Explanation {
  text: string;
  sourceCorpusIds: string[];
  verseLeakChecked: boolean;
}

/** Any result the workspace can show, kept together with the tool's text for highlighting. */
export type AnyResult =
  | { kind: "segment"; data: SegmentResult }
  | { kind: "rhythm"; data: RhythmResult }
  | { kind: "rhyme"; data: RhymeResult }
  | { kind: "rhythm_rhyme"; rhythm: RhythmResult; rhyme: RhymeResult }
  | { kind: "normalise"; data: NormaliseResult }
  | { kind: "pronounce"; data: PronounceResult }
  | { kind: "retrieve"; data: RetrieveResult };

export interface FeedbackResult {
  saved: number;
  changed: number;
  total: number;
}

/** A real poem from the local corpus for the guide's example buttons; the interface source holds no verse. */
export interface ExampleResult {
  corpusId: string;
  paragraph: string;
  line: string;
  query: string;
}
