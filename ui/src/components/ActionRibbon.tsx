import type { ReactNode } from "react";
import type { Bucket, Feature, Segment } from "../registry/types";
import { pick, useApp } from "../app/AppContext";
import { Breadcrumb } from "./Breadcrumb";
import { bucketColor } from "./BucketCard";

interface Props {
  segment: Segment;
  bucket: Bucket;
  feature: Feature | undefined;
  tabs: ReactNode;
}

/** Breadcrumb, bucket title and question, feature tabs, and the active feature's ethics note. */
export function ActionRibbon({ segment, bucket, feature, tabs }: Props) {
  const { t, lang } = useApp();
  return (
    <div className="border-b border-line bg-surface px-4 pb-1 pt-3" style={{ borderTop: `5px solid ${bucketColor(bucket.id)}` }}>
      <Breadcrumb
        items={[
          { label: t.nav.home, to: "/" },
          { label: pick(lang, segment.nameAr, segment.nameEn), to: `/s/${segment.id}` },
          { label: pick(lang, bucket.nameAr, bucket.nameEn) },
        ]}
      />
      <h1 className="mt-2 text-2xl font-bold">{pick(lang, bucket.nameAr, bucket.nameEn)}</h1>
      <p className="mb-3 text-muted">{pick(lang, bucket.questionAr, bucket.questionEn)}</p>
      {tabs}
      {feature && (feature.ethicsNoteAr || feature.ethicsNoteEn) && (
        <p className="mb-2 rounded-lg bg-raised px-3 py-2 text-sm">
          <strong>{t.needs.ethicsLabel}: </strong>
          {pick(lang, feature.ethicsNoteAr ?? "", feature.ethicsNoteEn ?? "")}
        </p>
      )}
    </div>
  );
}
