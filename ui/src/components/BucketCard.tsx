import { Link } from "react-router-dom";
import { Archive, BookOpen, Fingerprint, Gavel, GraduationCap, Lock, Mic, Scale, Search, Type, type LucideIcon } from "lucide-react";
import type { Bucket, BucketIcon, Feature } from "../registry/types";
import { bucketLocked, bucketStatus, liveFeatures } from "../registry/selectors";
import { fmt } from "../i18n";
import { pick, useApp } from "../app/AppContext";
import { StatusBadge } from "./StatusBadge";

const ICONS: Record<BucketIcon, LucideIcon> = {
  scale: Scale, type: Type, search: Search, "book-open": BookOpen, mic: Mic,
  "graduation-cap": GraduationCap, fingerprint: Fingerprint, archive: Archive, gavel: Gavel,
};

/** Each bucket has an accent from the two palettes; the name and icon always carry the meaning too. */
export const bucketColor = (id: string) => `rgb(var(--${id}))`;

export function BucketCard({ segmentId, bucket, features }: { segmentId: string; bucket: Bucket; features: Feature[] }) {
  const { t, lang } = useApp();
  const Icon = ICONS[bucket.icon];
  const status = bucketStatus(features);
  const live = liveFeatures(features).length;
  const liveText = live === 0 ? t.bucket.none : live === 1 ? t.bucket.liveOne : fmt(t.bucket.liveCount, { n: live });
  return (
    <Link
      to={`/s/${segmentId}/b/${bucket.id}`}
      style={{ borderTopColor: bucketColor(bucket.id), borderTopWidth: 5 }}
      className="group flex flex-col gap-3 rounded-2xl border border-line bg-surface p-5 transition-colors duration-200 ease-out hover:border-accent"
    >
      <div className="flex items-start justify-between">
        <span className="rounded-xl bg-raised p-3" style={{ color: bucketColor(bucket.id) }}>
          <Icon size={28} aria-hidden />
        </span>
        {bucketLocked(features) && <Lock size={18} aria-label={t.bucket.lockedAll} className="text-muted" />}
      </div>
      <div>
        <h2 className="text-2xl font-bold">{pick(lang, bucket.nameAr, bucket.nameEn)}</h2>
        <p className="text-sm text-muted" lang={lang === "ar" ? "en" : "ar"}>{pick(lang, bucket.nameEn, bucket.nameAr)}</p>
      </div>
      <p>{pick(lang, bucket.questionAr, bucket.questionEn)}</p>
      <div className="flex flex-wrap items-center gap-2">
        {status && <StatusBadge status={status} />}
        <span className="text-sm text-muted">{liveText}</span>
      </div>
      <ul className="mt-auto flex flex-wrap gap-1.5">
        {features.slice(0, 3).map((f) => (
          <li key={f.id} className="rounded-full border border-line px-2.5 py-0.5 text-xs">
            {pick(lang, f.nameAr, f.nameEn)}
          </li>
        ))}
      </ul>
    </Link>
  );
}
