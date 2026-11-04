import { describe, expect, it } from "vitest";
import { uiFiles } from "./helpers";

// Built from fragments so this file never contains the words it forbids.
const EN = ["me" + "ter", "me" + "tre", "wa" + "zn", "ba" + "ḥr", "ba" + "hr", "bu" + "hur", "tafʿ" + "īla", "taf'" + "ila", "scan" + "sion"];
const AR = ["و" + "زن", "ب" + "حر", "ب" + "حور", "تفع" + "يلة"];

const enRe = (w: string) => new RegExp(`(^|[^\\p{L}])${w}([^\\p{L}]|$)`, "iu"); // word boundary, English only
const files = uiFiles();

describe("banned vocabulary", () => {
  it("scans a meaningful number of files", () => expect(files.length).toBeGreaterThan(20));

  for (const w of EN) {
    it(`no English term "${w[0]}…" in identifiers, strings, comments or file names`, () => {
      const hits = files.filter((f) => enRe(w).test(f.text) || enRe(w).test(f.path)).map((f) => f.path);
      expect(hits).toEqual([]);
    });
  }
  for (const w of AR) {
    // Arabic attaches prefixes (ال، بال), so Arabic terms match as substrings.
    it(`no Arabic term "${w[0]}…" anywhere (substring match)`, () => {
      const hits = files.filter((f) => f.text.includes(w) || f.path.includes(w)).map((f) => f.path);
      expect(hits).toEqual([]);
    });
  }
});
