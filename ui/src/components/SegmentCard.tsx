import { Link } from "react-router-dom";
import { Archive, Feather, Headphones, Lock, School, Scale, Sparkles, type LucideIcon } from "lucide-react";
import { fmt } from "../i18n";
import { liveCount } from "../registry/selectors";
import type { Segment } from "../registry/types";
import { pick, useApp } from "../app/AppContext";

const ICONS: Record<Segment["icon"], LucideIcon> = {
  feather: Feather,
  headphones: Headphones,
  school: School,
  sparkles: Sparkles,
  archive: Archive,
  scale: Scale,
};

export function SegmentCard({ segment }: { segment: Segment }) {
  const { t, lang } = useApp();
  const Icon = ICONS[segment.icon];
  const n = liveCount(segment.id);
  const live = n === 0 ? t.segmentCard.noLive : n === 1 ? t.segmentCard.liveTool : fmt(t.segmentCard.liveTools, { n });
  return (
    <Link
      to={`/s/${segment.id}`}
      className="group flex flex-col gap-3 rounded-2xl border border-line bg-surface p-5 transition-colors duration-200 ease-out hover:border-accent"
    >
      <div className="flex items-start justify-between">
        <span className="rounded-xl bg-raised p-3 text-accent">
          <Icon size={26} aria-hidden />
        </span>
        {segment.gate === "curation" && (
          <span className="inline-flex items-center gap-1 text-sm text-muted">
            <Lock size={16} aria-hidden />
            {t.segmentCard.locked}
          </span>
        )}
      </div>
      <div>
        <h2 className="text-xl font-semibold">{pick(lang, segment.nameAr, segment.nameEn)}</h2>
        <p className="text-sm text-muted" lang={lang === "ar" ? "en" : "ar"}>
          {pick(lang, segment.nameEn, segment.nameAr)}
        </p>
      </div>
      <div className="mt-auto flex flex-wrap items-center gap-2 text-sm">
        <span className="rounded-full border border-line px-2.5 py-0.5">{t.gate[segment.gate]}</span>
        <span className="text-muted">{live}</span>
      </div>
    </Link>
  );
}
