import type { CharSpan } from "../engine/types";

export type HighlightKind = "kasr" | "reference" | "rawi" | "normalise" | "pronounce" | "search";

export interface Mark {
  id: string;
  kind: HighlightKind;
  span: CharSpan;
}

export interface Piece {
  text: string;
  start: number;
  end: number;
  /** Marks covering this piece, outermost first. */
  markIds: string[];
  kinds: HighlightKind[];
}

/**
 * Splits `text` at every mark boundary. Offsets are UTF-16 code-unit offsets into the text exactly as typed,
 * which is what the engine returns; nothing is stripped or normalised, so diacritics and mixed whitespace
 * keep their positions. Spans outside the text are clamped; empty or inverted spans are ignored.
 */
export function splitByMarks(text: string, marks: Mark[], extraCuts: number[] = []): Piece[] {
  const len = text.length;
  const valid = marks
    .map((m) => ({ ...m, span: { start: Math.max(0, m.span.start), end: Math.min(len, m.span.end) } }))
    .filter((m) => m.span.end > m.span.start);

  const cuts = new Set<number>([0, len]);
  for (const c of extraCuts) if (c > 0 && c < len) cuts.add(c);
  for (const m of valid) {
    cuts.add(m.span.start);
    cuts.add(m.span.end);
  }
  const points = [...cuts].sort((a, b) => a - b);

  const pieces: Piece[] = [];
  for (let i = 0; i < points.length - 1; i++) {
    const start = points[i];
    const end = points[i + 1];
    if (end <= start) continue;
    const covering = valid.filter((m) => m.span.start <= start && m.span.end >= end);
    pieces.push({
      text: text.slice(start, end),
      start,
      end,
      markIds: covering.map((m) => m.id),
      kinds: covering.map((m) => m.kind),
    });
  }
  return pieces;
}

/** Offsets of each line start, so the line-number gutter and the editor agree with engine offsets. */
export function lineStarts(text: string): number[] {
  const starts = [0];
  for (let i = 0; i < text.length; i++) if (text[i] === "\n") starts.push(i + 1);
  return starts;
}
