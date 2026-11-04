import { useRef, type KeyboardEvent } from "react";
import { Lock } from "lucide-react";
import type { Feature } from "../registry/types";
import { pick, useApp } from "../app/AppContext";
import { StatusBadge } from "./StatusBadge";

interface Props {
  features: Feature[];
  activeId: string;
  onSelect: (id: string) => void;
  panelId: string;
}

/** ARIA tabs pattern: roving tabindex, arrow keys follow the reading direction, Home/End jump to the ends. */
export function FeatureTabs({ features, activeId, onSelect, panelId }: Props) {
  const { t, lang } = useApp();
  const refs = useRef<Record<string, HTMLButtonElement | null>>({});

  const move = (to: number) => {
    const f = features[(to + features.length) % features.length];
    onSelect(f.id);
    refs.current[f.id]?.focus();
  };
  const onKey = (e: KeyboardEvent, index: number) => {
    const forward = lang === "ar" ? "ArrowLeft" : "ArrowRight"; // in RTL the next tab is on the left
    const back = lang === "ar" ? "ArrowRight" : "ArrowLeft";
    if (e.key === forward) move(index + 1);
    else if (e.key === back) move(index - 1);
    else if (e.key === "Home") move(0);
    else if (e.key === "End") move(features.length - 1);
    else return;
    e.preventDefault();
  };

  return (
    <div role="tablist" aria-label={t.bucket.tabs} className="flex gap-2 overflow-x-auto pb-2">
      {features.map((f, i) => {
        const active = f.id === activeId;
        return (
          <button
            key={f.id}
            ref={(el) => { refs.current[f.id] = el; }}
            role="tab"
            id={`tab-${f.id}`}
            aria-selected={active}
            aria-controls={panelId}
            tabIndex={active ? 0 : -1}
            onClick={() => onSelect(f.id)}
            onKeyDown={(e) => onKey(e, i)}
            className={`flex shrink-0 flex-col items-start gap-1 rounded-xl border px-3 py-2 text-start ${
              active ? "border-accent bg-raised" : f.status === "phase1" ? "border-line bg-surface" : "border-line/70 bg-bg"
            }`}
          >
            <span className="flex items-center gap-1.5 font-semibold">
              {f.locked && <Lock size={14} aria-label={t.segmentCard.locked} />}
              {pick(lang, f.nameAr, f.nameEn)}
            </span>
            <StatusBadge status={f.status} openDecision={f.openDecision} />
          </button>
        );
      })}
    </div>
  );
}
