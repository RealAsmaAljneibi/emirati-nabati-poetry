import { Outlet } from "react-router-dom";
import { useApp } from "./AppContext";
import { ThemeToggle } from "../components/ThemeToggle";

export function Layout() {
  const { t, toggleLang } = useApp();
  return (
    <div className="min-h-screen flex flex-col">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:m-2 focus:rounded focus:bg-accent focus:px-3 focus:py-2 focus:text-accent-ink"
      >
        {t.nav.skip}
      </a>
      <header className="flex items-center justify-between gap-3 px-4 py-3 border-b border-line bg-surface">
        <span className="font-semibold text-lg">{t.appName}</span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={toggleLang}
            className="rounded-lg border border-line px-3 py-1.5 text-sm hover:bg-raised"
          >
            {t.lang.toggle}
          </button>
          <ThemeToggle />
        </div>
      </header>
      <main id="main" className="flex-1 fade-in">
        <Outlet />
      </main>
    </div>
  );
}
