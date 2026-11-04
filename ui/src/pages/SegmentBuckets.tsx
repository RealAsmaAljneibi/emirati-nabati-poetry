import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getSegment, settingsFor, visibleBuckets, visibleFeatures } from "../registry/selectors";
import { Breadcrumb } from "../components/Breadcrumb";
import { BucketCard } from "../components/BucketCard";
import { EmptyState } from "../components/EmptyState";
import { StatusBadge } from "../components/StatusBadge";
import { pick, useApp } from "../app/AppContext";

export function SegmentBuckets() {
  const { segmentId = "" } = useParams();
  const { t, lang } = useApp();
  const segment = getSegment(segmentId);
  const [showLater, setShowLater] = useState(false);

  if (!segment) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-8">
        <EmptyState>{t.needs.notFound}</EmptyState>
        <Link to="/" className="mt-3 inline-block underline">{t.nav.home}</Link>
      </div>
    );
  }
  const buckets = visibleBuckets(segment.id, showLater);
  const settings = settingsFor(segment.id);
  return (
    <div className="mx-auto max-w-6xl px-4 py-6">
      <Breadcrumb items={[{ label: t.nav.home, to: "/" }, { label: pick(lang, segment.nameAr, segment.nameEn) }]} />
      <h1 className="mt-3 text-3xl font-bold">{pick(lang, segment.nameAr, segment.nameEn)}</h1>
      <p className="mb-4 mt-2 max-w-3xl text-muted">{t.needs.badgeLegend}</p>

      <button
        type="button"
        onClick={() => setShowLater((v) => !v)}
        aria-pressed={showLater}
        className="mb-5 rounded-lg border border-line px-3 py-1.5 text-sm hover:bg-raised"
      >
        {showLater ? t.needs.hideLater : t.needs.showLater}
      </button>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {buckets.map((b) => (
          <BucketCard key={b.id} segmentId={segment.id} bucket={b} features={visibleFeatures(segment.id, b.id, showLater)} />
        ))}
      </div>

      {settings.length > 0 && (
        <section aria-labelledby="settings-h" className="mt-8 rounded-2xl border border-line bg-surface p-4">
          <h2 id="settings-h" className="mb-2 text-lg font-semibold">{t.settings.title}</h2>
          <ul className="flex flex-col gap-2">
            {settings.map((f) => (
              <li key={f.id} className="flex flex-wrap items-center justify-between gap-2">
                <span>
                  <span className="font-semibold">{pick(lang, f.nameAr, f.nameEn)}</span>
                  <span className="block text-sm text-muted">{t.settings.inactive}</span>
                </span>
                <StatusBadge status={f.status} />
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
