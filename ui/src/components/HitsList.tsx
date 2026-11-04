import type { RetrieveResult } from "../engine/types";
import { useApp } from "../app/AppContext";

interface Props {
  hits: RetrieveResult["hits"] | null;
  activeId: string | null;
  onSelect: (id: string) => void;
}

/** Retrieval hits as evidence: corpus_id, poet, source, score and method. Never a verdict. */
export function HitsList({ hits, activeId, onSelect }: Props) {
  const { t } = useApp();
  if (!hits) return null;
  if (hits.length === 0) return <p className="text-muted">{t.states.noHits}</p>;
  return (
    <ul className="flex flex-col gap-2">
      {hits.map((h, i) => (
        <li key={`${h.corpusId}-${i}`}>
          <button
            type="button"
            onClick={() => onSelect(`hit-${i}`)}
            aria-pressed={activeId === `hit-${i}`}
            className={`w-full rounded-xl border p-3 text-start ${
              activeId === `hit-${i}` ? "border-accent bg-raised" : "border-line bg-surface"
            }`}
          >
            <dl className="grid grid-cols-2 gap-x-4 gap-y-1 text-sm sm:grid-cols-5">
              <div><dt className="text-muted">{t.workspace.corpusId}</dt><dd><bdi>{h.corpusId}</bdi></dd></div>
              <div><dt className="text-muted">{t.workspace.poet}</dt><dd>{h.poet}</dd></div>
              <div><dt className="text-muted">{t.workspace.source}</dt><dd><bdi>{h.sourceId}</bdi></dd></div>
              <div><dt className="text-muted">{t.workspace.score}</dt><dd>{h.score.toFixed(3)}</dd></div>
              <div><dt className="text-muted">{t.workspace.method1}</dt><dd>{h.method}</dd></div>
            </dl>
          </button>
        </li>
      ))}
    </ul>
  );
}
