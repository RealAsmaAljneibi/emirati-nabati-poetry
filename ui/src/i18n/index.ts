import { ar } from "./strings.ar";
import { en } from "./strings.en";
import type { Strings } from "./strings.ar";

export type Lang = "ar" | "en";
export const STRINGS: Record<Lang, Strings> = { ar, en };

export const fmt = (s: string, vars: Record<string, string | number>): string =>
  s.replace(/\{(\w+)\}/g, (_, k: string) => String(vars[k] ?? ""));
