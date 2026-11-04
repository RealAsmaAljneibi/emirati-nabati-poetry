import type { RetrieveResult } from "../engine/types";
import { HitsList } from "./HitsList";
import { useApp } from "../app/AppContext";

interface Props {
  query: string;
  onQuery: (q: string) => void;
  method: "bm25" | "embedding" | "both";
  onMethod: (m: "bm25" | "embedding" | "both") => void;
  onSubmit: () => void;
  hits: RetrieveResult["hits"] | null;
  activeId: string | null;
  onSelect: (id: string) => void;
}

/** Fragment Search uses a query field and a results list instead of the full editor. */
export function FragmentSearch({ query, onQuery, method, onMethod, onSubmit, hits, activeId, onSelect }: Props) {
  const { t } = useApp();
  return (
    <div className="flex flex-col gap-4">
      <form
        className="flex flex-col gap-3 sm:flex-row"
        onSubmit={(e) => {
          e.preventDefault();
          onSubmit();
        }}
      >
        <label className="flex-1">
          <span className="sr-only">{t.workspace.queryLabel}</span>
          <input
            value={query}
            onChange={(e) => onQuery(e.target.value)}
            placeholder={t.workspace.queryPlaceholder}
            autoComplete="off"
            spellCheck={false}
            className="verse w-full rounded-xl border border-line bg-surface px-4"
            style={{ lineHeight: "2.4" }}
          />
        </label>
        <label className="flex items-center gap-2 text-sm">
          <span>{t.workspace.method}</span>
          <select
            value={method}
            onChange={(e) => onMethod(e.target.value as Props["method"])}
            className="rounded-lg border border-line bg-surface px-2 py-2"
          >
            <option value="bm25">{t.workspace.methodBm25}</option>
            <option value="embedding">{t.workspace.methodEmbedding}</option>
            <option value="both">{t.workspace.methodBoth}</option>
          </select>
        </label>
        <button type="submit" className="rounded-lg bg-accent px-5 py-2 font-semibold text-accent-ink">
          {t.workspace.search}
        </button>
      </form>

      <HitsList hits={hits} activeId={activeId} onSelect={onSelect} />
    </div>
  );
}
