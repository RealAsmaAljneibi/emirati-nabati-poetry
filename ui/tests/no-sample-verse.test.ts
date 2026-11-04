import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { UI_ROOT } from "./helpers";

describe("no sample verse", () => {
  it("commits no .json fixture", () => {
    const dir = join(UI_ROOT, "dev-fixtures");
    expect(existsSync(dir)).toBe(true);
    expect(readdirSync(dir).filter((n) => n.endsWith(".json"))).toEqual([]);
  });

  it("starts the canvas empty", () => {
    const src = readFileSync(join(UI_ROOT, "src/pages/BucketWorkspace.tsx"), "utf8");
    expect(src).toMatch(/useState\(""\); \/\/ the canvas starts empty and is shared/);
  });
});
