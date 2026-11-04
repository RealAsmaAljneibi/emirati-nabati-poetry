import { describe, expect, it } from "vitest";
import { ar } from "../src/i18n/strings.ar";
import { en } from "../src/i18n/strings.en";
import { BUCKETS } from "../src/registry/buckets";
import { FEATURES } from "../src/registry/features";

const collect = (o: unknown, out: string[] = []): string[] => {
  if (typeof o === "string") out.push(o);
  else if (o && typeof o === "object") Object.values(o).forEach((v) => collect(v, out));
  return out;
};

const labels = [
  ...collect(ar),
  ...collect(en),
  ...FEATURES.flatMap((f) => [f.nameAr, f.nameEn, f.descriptionAr, f.descriptionEn, f.ethicsNoteAr ?? "", f.ethicsNoteEn ?? ""]),
  ...BUCKETS.flatMap((b) => [b.nameAr, b.nameEn, b.questionAr, b.questionEn]),
];

const FORBIDDEN_EN = [
  "generate", "write for me", "continue", "complete", "auto-complete", "autocomplete", "fix my bayt", "improve",
  "rewrite", "suggest next line", "apply suggestion", "in the style of", "make it rhyme", "paraphrase",
];
const FORBIDDEN_AR = ["اكتب لي", "أكمل", "حسّن البيت", "حسن البيت", "أعد الصياغة", "صحّح البيت", "صحح البيت"];

describe("no composer affordance", () => {
  for (const phrase of FORBIDDEN_EN) {
    it(`no "${phrase}" label`, () => {
      const re = new RegExp(`(^|[^a-z])${phrase.replace(/[-]/g, "[- ]?")}([^a-z]|$)`, "i");
      expect(labels.filter((l) => re.test(l))).toEqual([]);
    });
  }
  for (const phrase of FORBIDDEN_AR) {
    it(`no "${phrase}" label`, () => expect(labels.filter((l) => l.includes(phrase))).toEqual([]));
  }
  it("never says plagiarised, stolen, fake or AI-written", () => {
    const re = /plagiari|stolen|\bfake\b|ai-written|سرق|مزيف|منتحل/i;
    expect(labels.filter((l) => re.test(l))).toEqual([]);
  });
});
