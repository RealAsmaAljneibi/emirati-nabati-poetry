import { Monitor, Moon, Sun } from "lucide-react";
import { useApp } from "../app/AppContext";

export function ThemeToggle() {
  const { t, theme, cycleTheme } = useApp();
  const label = theme === "night" ? t.theme.night : theme === "sand" ? t.theme.sand : t.theme.auto;
  const Icon = theme === "night" ? Moon : theme === "sand" ? Sun : Monitor;
  return (
    <button
      type="button"
      onClick={cycleTheme}
      aria-label={`${t.theme.toggle}: ${label}`}
      title={`${t.theme.toggle}: ${label}`}
      className="inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm hover:bg-raised"
    >
      <Icon size={16} aria-hidden />
      <span>{label}</span>
    </button>
  );
}
