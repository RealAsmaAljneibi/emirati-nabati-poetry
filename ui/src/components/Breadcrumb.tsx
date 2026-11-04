import { Link } from "react-router-dom";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { useApp } from "../app/AppContext";

export interface Crumb {
  label: string;
  to?: string;
}

export function Breadcrumb({ items }: { items: Crumb[] }) {
  const { t, lang } = useApp();
  const Sep = lang === "ar" ? ChevronLeft : ChevronRight;
  return (
    <nav aria-label={t.nav.breadcrumb} className="text-sm text-muted">
      <ol className="flex flex-wrap items-center gap-1.5">
        {items.map((c, i) => (
          <li key={i} className="flex items-center gap-1.5">
            {i > 0 && <Sep size={14} aria-hidden />}
            {c.to ? (
              <Link to={c.to} className="underline underline-offset-4 hover:text-ink">
                {c.label}
              </Link>
            ) : (
              <span aria-current="page" className="text-ink font-semibold">
                {c.label}
              </span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
