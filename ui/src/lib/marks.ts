import type { AnyResult, RhythmResult, RhymeResult } from "../engine/types";
import type { Mark } from "./spans";

export interface Finding {
  id: string;
  kind: "kasr" | "rawi" | "normalise" | "pronounce" | "search" | "reference";
  span: { start: number; end: number } | null;
  noteCode?: string;
  confidence?: number;
  referenceId?: string;
  baytIndex?: number;
  consistent?: boolean | null;
  from?: string;
  to?: string;
  ruleId?: string;
  corpusId?: string;
}

function rhythmFindings(r: RhythmResult): Finding[] {
  const out: Finding[] = r.kasr.map((k, i) => ({
    id: `kasr-${i}`,
    kind: "kasr",
    span: k.span,
    noteCode: k.noteCode,
    confidence: k.confidence,
    referenceId: k.departsFromReferenceId,
  }));
  for (const h of r.hemistichs) {
    if (r.referenceHemistichIds.includes(h.id)) {
      out.push({ id: `ref-${h.id}`, kind: "reference", span: h.span });
    }
  }
  return out;
}

function rhymeFindings(r: RhymeResult): Finding[] {
  const out: Finding[] = r.perBayt.map((b) => ({
    id: `rawi-${b.baytIndex}`,
    kind: "rawi",
    span: b.rawiSpan,
    baytIndex: b.baytIndex,
    consistent: b.consistent,
  }));
  return out;
}

export function findingsOf(result: AnyResult | null): Finding[] {
  if (!result) return [];
  switch (result.kind) {
    case "rhythm":
      return rhythmFindings(result.data);
    case "rhyme":
      return rhymeFindings(result.data);
    case "rhythm_rhyme":
      return [...rhythmFindings(result.rhythm), ...rhymeFindings(result.rhyme)];
    case "normalise":
      return result.data.edits.map((e, i) => ({
        id: `norm-${i}`, kind: "normalise", span: e.span, from: e.from, to: e.to, ruleId: e.ruleId,
      }));
    case "pronounce":
      return result.data.edits.map((e, i) => ({ id: `pron-${i}`, kind: "pronounce", span: e.span, ruleId: e.ruleId }));
    case "retrieve":
      return result.data.hits.map((h, i) => ({
        id: `hit-${i}`, kind: "search", span: h.matchedSpan ?? null, corpusId: h.corpusId,
      }));
    default:
      return [];
  }
}

export const marksOf = (findings: Finding[]): Mark[] =>
  findings.filter((f) => f.span).map((f) => ({ id: f.id, kind: f.kind, span: f.span! }));

export function flagsOf(result: AnyResult | null): string[] {
  if (!result) return [];
  switch (result.kind) {
    case "segment":
    case "rhythm":
    case "rhyme":
      return result.data.flags;
    case "rhythm_rhyme":
      return [...new Set([...result.rhythm.flags, ...result.rhyme.flags])];
    default:
      return [];
  }
}
