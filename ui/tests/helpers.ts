import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

export const UI_ROOT = join(__dirname, "..");

/** Every source/doc file we write under ui/ (not dependencies, build output or this folder's own tests). */
export function uiFiles(exts = [".ts", ".tsx", ".css", ".md", ".html", ".json"]): { path: string; text: string }[] {
  const out: { path: string; text: string }[] = [];
  const walk = (dir: string) => {
    for (const name of readdirSync(dir)) {
      if (name === "node_modules" || name === "dist" || name === "tests" || name === "package-lock.json") continue;
      const p = join(dir, name);
      if (statSync(p).isDirectory()) walk(p);
      else if (exts.some((e) => name.endsWith(e))) out.push({ path: relative(UI_ROOT, p), text: readFileSync(p, "utf8") });
    }
  };
  walk(UI_ROOT);
  return out;
}

/** Text docs under the repo's docs/ folder, minus prompts (which quote what they forbid) and bulky inputs. */
export function docFiles(): { path: string; text: string }[] {
  const root = join(UI_ROOT, "..", "docs");
  const skip = new Set(["prompts", "inputs", "diwans", "knowledge", "rights", "papers"]);
  const out: { path: string; text: string }[] = [];
  const walk = (dir: string) => {
    for (const name of readdirSync(dir)) {
      const p = join(dir, name);
      if (statSync(p).isDirectory()) {
        if (!skip.has(name)) walk(p);
      } else if (/\.(md|txt|csv|json)$/.test(name) && statSync(p).size < 2_000_000) {
        out.push({ path: relative(join(UI_ROOT, ".."), p), text: readFileSync(p, "utf8") });
      }
    }
  };
  walk(root);
  return out;
}
