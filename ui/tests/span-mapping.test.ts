import { describe, expect, it } from "vitest";
import { lineStarts, splitByMarks } from "../src/lib/spans";

// Placeholder letters and the literal «[بيت: corpus_id]» stand in for text; no verse is written here.
const FATHA = "\u064E";
const SHADDA = "\u0651";
const NBSP = "\u00A0";
const text = `[بيت: corpus_id]\t${NBSP}  بـ${FATHA}ـ${SHADDA}ب\n\n[بيت: corpus_id]`;

describe("span mapping", () => {
  it("reassembles to the exact original text", () => {
    const marks = [{ id: "m", kind: "kasr" as const, span: { start: 3, end: 9 } }];
    expect(splitByMarks(text, marks).map((p) => p.text).join("")).toBe(text);
  });

  it("highlights the exact characters, diacritics included", () => {
    const start = text.indexOf("بـ");
    const end = text.indexOf(SHADDA) + 2; // through the shadda and the letter after it
    const marked = splitByMarks(text, [{ id: "m", kind: "rawi", span: { start, end } }]).filter((p) => p.markIds.length);
    expect(marked).toHaveLength(1);
    expect(marked[0].text).toBe(text.slice(start, end));
    expect(marked[0].text).toContain(FATHA);
    expect(marked[0].text).toContain(SHADDA);
  });

  it("keeps offsets over tabs, no-break spaces and blank lines", () => {
    const at = text.indexOf("\n\n");
    const [piece] = splitByMarks(text, [{ id: "m", kind: "kasr", span: { start: at, end: at + 2 } }]).filter((p) => p.markIds.length);
    expect(piece.text).toBe("\n\n");
    expect(piece.start).toBe(at);
  });

  it("handles overlapping marks and boundary cuts", () => {
    const pieces = splitByMarks(
      text,
      [{ id: "a", kind: "kasr", span: { start: 0, end: 10 } }, { id: "b", kind: "reference", span: { start: 5, end: 15 } }],
      [10],
    );
    const both = pieces.find((p) => p.markIds.length === 2)!;
    expect(both.start).toBe(5);
    expect(both.end).toBe(10);
    expect(pieces.some((p) => p.start === 10)).toBe(true);
  });

  it("clamps and ignores bad spans", () => {
    const out = splitByMarks("abc", [
      { id: "x", kind: "kasr", span: { start: -5, end: 99 } },
      { id: "y", kind: "kasr", span: { start: 2, end: 2 } },
    ]);
    expect(out.map((p) => p.text).join("")).toBe("abc");
    expect(out.every((p) => !p.markIds.includes("y"))).toBe(true);
  });

  it("computes line starts for the gutter", () => {
    expect(lineStarts("ab\ncd\n")).toEqual([0, 3, 6]);
  });
});
