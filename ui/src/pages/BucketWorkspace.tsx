import { useState } from "react";
import { Link, Navigate, useParams, useSearchParams } from "react-router-dom";
import { defaultFeature, getBucket, getFeature, getSegment, resolveFeatureView, visibleBuckets, visibleFeatures } from "../registry/selectors";
import { ActionRibbon } from "../components/ActionRibbon";
import { FeatureTabs } from "../components/FeatureTabs";
import { FeatureWorkspace } from "../components/FeatureWorkspace";
import { LockedGate } from "../components/LockedGate";
import { LaterPhasePanel } from "../components/LaterPhasePanel";
import { EmptyState } from "../components/EmptyState";
import { useApp } from "../app/AppContext";

export function BucketWorkspace() {
  const { segmentId = "", bucketId = "" } = useParams();
  const segment = getSegment(segmentId);
  const bucket = getBucket(bucketId);
  const { t } = useApp();

  if (!segment) return <Navigate to="/" replace />;
  // An unknown bucket, or one this segment does not show, goes back to the segment's bucket cards.
  if (!bucket || !segment.bucketIds.includes(bucket.id)) return <Navigate to={`/s/${segment.id}`} replace />;
  if (visibleBuckets(segment.id, true).every((b) => b.id !== bucket.id)) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-8">
        <EmptyState>{t.bucket.notFound}</EmptyState>
        <Link to={`/s/${segment.id}`} className="mt-3 inline-block underline">{t.nav.back}</Link>
      </div>
    );
  }
  return <BucketInner key={`${segment.id}/${bucket.id}`} segmentId={segment.id} bucketId={bucket.id} />;
}

function BucketInner({ segmentId, bucketId }: { segmentId: string; bucketId: string }) {
  const segment = getSegment(segmentId)!;
  const bucket = getBucket(bucketId)!;
  const [params, setParams] = useSearchParams();
  const [text, setText] = useState(""); // the canvas starts empty and is shared across this bucket's tabs

  // `later` features are reachable by link, so the tabs include them when the link names one.
  const asked = getFeature(params.get("f") ?? "");
  const hasLiveOrPlanned = visibleFeatures(segment.id, bucket.id, false).length > 0;
  const showLater = asked?.status === "later" || !hasLiveOrPlanned;
  const features = visibleFeatures(segment.id, bucket.id, showLater);
  // A feature this segment does not see falls back to the bucket's default tab.
  const active = features.find((f) => f.id === asked?.id) ?? defaultFeature(features);
  const panelId = "feature-panel";

  const view = active ? resolveFeatureView(active) : null;
  return (
    <div className="flex min-h-[calc(100vh-3.5rem)] flex-col">
      <ActionRibbon
        segment={segment}
        bucket={bucket}
        feature={active}
        tabs={
          active && (
            <FeatureTabs features={features} activeId={active.id} panelId={panelId} onSelect={(id) => setParams({ f: id })} />
          )
        }
      />
      <div
        role="tabpanel"
        id={panelId}
        aria-labelledby={active ? `tab-${active.id}` : undefined}
        className="mx-auto w-full max-w-7xl min-w-0 flex-1 px-4 py-4"
      >
        {active && view === "workspace" && <FeatureWorkspace key={active.id} tool={active} text={text} onText={setText} />}
        {active && view === "locked_gate" && <LockedGate feature={active} />}
        {active && view === "later_phase" && <LaterPhasePanel tool={active} />}
      </div>
    </div>
  );
}
