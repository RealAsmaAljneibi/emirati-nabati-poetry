import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { UI_ROOT } from "./helpers";

const css = readFileSync(join(UI_ROOT, "src/styles/tokens.css"), "utf8");

function block(selector: string): Record<string, number[]> {
  const body = css.split(selector)[1].split("}")[0];
  const out: Record<string, number[]> = {};
  for (const m of body.matchAll(/--([a-z0-9-]+):\s*(\d+) (\d+) (\d+)/g)) out[m[1]] = [+m[2], +m[3], +m[4]];
  return out;
}
const lum = ([r, g, b]: number[]) => {
  const f = (x: number) => ((x /= 255) <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
};
const ratio = (a: number[], b: number[]) => {
  const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

describe("WCAG AA contrast", () => {
  for (const [name, sel] of [["Sand Dunes", ':root[data-theme="sand"]'], ["Desert Night", ':root[data-theme="night"]']] as const) {
    const t = block(sel);
    it(`${name}: body text and secondary text`, () => {
      for (const bg of ["bg", "surface", "raised"]) {
        expect(ratio(t.ink, t[bg]), `ink/${bg}`).toBeGreaterThanOrEqual(4.5);
        expect(ratio(t.muted, t[bg]), `muted/${bg}`).toBeGreaterThanOrEqual(4.5);
      }
    });
    it(`${name}: accent, buttons and highlight colours`, () => {
      expect(ratio(t["accent-ink"], t.accent)).toBeGreaterThanOrEqual(4.5);
      for (const c of ["accent", "warn", "ok"]) {
        for (const bg of ["bg", "surface"]) expect(ratio(t[c], t[bg]), `${c}/${bg}`).toBeGreaterThanOrEqual(3);
      }
    });
    it(`${name}: the nine bucket accents are readable on every surface`, () => {
      for (let i = 1; i <= 9; i++) {
        for (const bg of ["bg", "surface", "raised"]) expect(ratio(t[`b${i}`], t[bg]), `b${i}/${bg}`).toBeGreaterThanOrEqual(4.5);
      }
    });
  }
});
