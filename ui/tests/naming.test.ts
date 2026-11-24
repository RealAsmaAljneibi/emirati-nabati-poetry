import { describe, expect, it } from "vitest";
import { docFiles, uiFiles } from "./helpers";

const ui = uiFiles();
const docs = docFiles();
const hasText = (re: RegExp, files = ui) => files.filter((f) => re.test(f.text) || re.test(f.path)).map((f) => f.path);

describe("naming", () => {
  it("spells the poem-topic field with the final h", () => expect(hasText(new RegExp("gha" + "rad(?!h)", "i"))).toEqual([]));
  it("does not use the old product name as a label", () => expect(hasText(new RegExp("maj" + "lis|م" + "جلس", "i"))).toEqual([]));
  it("has one expert, never experts", () => expect(hasText(/\bexperts\b|الخبراء/i)).toEqual([]));
});

describe("no partner institution named in ui/ or docs/", () => {
  // Built from fragments so this file never contains the names it forbids. docs/prompts, inputs, diwans and papers are
  // skipped: prompts quote what they forbid, papers are third-party (git-ignored), the others are data.
  const NAMES = [
    "MB" + "ZUAI",
    "Mohamed bin " + "Zayed",
    "محمد بن " + "زايد",
    "Ka" + "nz",
    "كنز " + "الجيل",
    "Arabic Language " + "Cent",
    "مركز اللغة " + "العربية",
    "\\bA" + "LC\\b",
  ];
  for (const n of NAMES) {
    it(`no "${n.slice(0, 3)}…" in ui/`, () => expect(hasText(new RegExp(n, "i"))).toEqual([]));
    it(`no "${n.slice(0, 3)}…" in docs/`, () => expect(hasText(new RegExp(n, "i"), docs)).toEqual([]));
  }
});
