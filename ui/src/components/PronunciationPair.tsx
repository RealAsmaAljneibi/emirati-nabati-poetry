import type { PronounceResult } from "../engine/types";
import { useApp } from "../app/AppContext";
import { splitByMarks } from "../lib/spans";

/** Orthographic and phonetic forms side by side. Both are engine output and are never altered here. */
export function PronunciationPair({ data }: { data: PronounceResult }) {
  const { t } = useApp();
  const pieces = splitByMarks(
    data.orthographic,
    data.edits.map((e, i) => ({ id: `pron-${i}`, kind: "pronounce" as const, span: e.span })),
  );
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <section className="rounded-xl border border-line bg-surface p-3">
        <h3 className="mb-1 text-sm font-semibold text-muted">{t.workspace.orthographic}</h3>
        <p className="verse" style={{ lineHeight: "2.4" }}>
          {pieces.map((p) => (
            <span key={p.start} className={p.kinds.length ? "hl hl-pronounce" : undefined}>
              {p.text}
            </span>
          ))}
        </p>
      </section>
      <section className="rounded-xl border border-line bg-surface p-3">
        <h3 className="mb-1 text-sm font-semibold text-muted">{t.workspace.phonetic}</h3>
        <p className="verse" style={{ lineHeight: "2.4" }}>{data.phonetic}</p>
      </section>
    </div>
  );
}
