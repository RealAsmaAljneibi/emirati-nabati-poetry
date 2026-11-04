import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { STRINGS, type Lang } from "../i18n";
import type { Strings } from "../i18n/strings.ar";
import type { EngineAdapter } from "../engine/adapter";
import { mockAdapter } from "../engine/mockAdapter";

export type Theme = "auto" | "night" | "sand";

interface AppValue {
  lang: Lang;
  t: Strings;
  toggleLang: () => void;
  theme: Theme;
  cycleTheme: () => void;
  engine: EngineAdapter;
}

const Ctx = createContext<AppValue | null>(null);

const read = (key: string): string | null => {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
};
const write = (key: string, value: string) => {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* storage can be blocked; the app works without it */
  }
};

const THEME_ORDER: Theme[] = ["auto", "night", "sand"];

export function AppProvider({ children, engine = mockAdapter }: { children: ReactNode; engine?: EngineAdapter }) {
  const [lang, setLang] = useState<Lang>(() => (read("ep.lang") === "en" ? "en" : "ar"));
  const [theme, setTheme] = useState<Theme>(() => {
    const saved = read("ep.theme");
    return saved === "night" || saved === "sand" ? saved : "auto";
  });

  useEffect(() => {
    const el = document.documentElement;
    el.lang = lang;
    el.dir = lang === "ar" ? "rtl" : "ltr";
    write("ep.lang", lang);
  }, [lang]);

  useEffect(() => {
    const el = document.documentElement;
    if (theme === "auto") el.removeAttribute("data-theme");
    else el.setAttribute("data-theme", theme);
    write("ep.theme", theme);
  }, [theme]);

  const toggleLang = useCallback(() => setLang((l) => (l === "ar" ? "en" : "ar")), []);
  const cycleTheme = useCallback(
    () => setTheme((th) => THEME_ORDER[(THEME_ORDER.indexOf(th) + 1) % THEME_ORDER.length]),
    [],
  );

  const value = useMemo(
    () => ({ lang, t: STRINGS[lang], toggleLang, theme, cycleTheme, engine }),
    [lang, toggleLang, theme, cycleTheme, engine],
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useApp(): AppValue {
  const v = useContext(Ctx);
  if (!v) throw new Error("useApp outside AppProvider");
  return v;
}

/** Picks the Arabic or English half of a bilingual field. */
export const pick = (lang: Lang, ar: string, en: string) => (lang === "ar" ? ar : en);
