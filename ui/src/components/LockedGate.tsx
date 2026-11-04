import { Lock } from "lucide-react";
import type { Feature } from "../registry/types";
import { pick, useApp } from "../app/AppContext";

/** Sign-in stub: no real authentication in Phase 1. */
export function LockedGate({ feature }: { feature: Feature }) {
  const { t, lang } = useApp();
  return (
    <section className="mx-auto max-w-xl rounded-2xl border border-line bg-surface p-6 text-center">
      <Lock className="mx-auto mb-3 text-accent" size={32} aria-hidden />
      <h2 className="mb-1 text-xl font-semibold">{t.locked.title}</h2>
      <p className="mb-2 font-semibold">{pick(lang, feature.nameAr, feature.nameEn)}</p>
      <p className="mb-5 text-muted">{t.locked.body}</p>
      <div className="flex flex-wrap justify-center gap-3">
        {[t.locked.curator, t.locked.expert].map((label) => (
          <button
            key={label}
            type="button"
            disabled
            aria-disabled
            className="rounded-lg border border-line px-4 py-2 text-muted opacity-80"
          >
            {label} · {t.locked.notActive}
          </button>
        ))}
      </div>
    </section>
  );
}
