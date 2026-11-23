import { useApp } from "../app/AppContext";
import { fmt } from "../i18n";
import type { Finding } from "../lib/marks";
import type { RhythmResult } from "../engine/types";

interface Props {
  findings: Finding[];
  activeId: string | null;
  onSelect: (id: string) => void;
  pattern?: RhythmResult["pattern"];
  rhythmName?: RhythmResult["rhythmName"];
}

export function FindingsList({ findings, activeId, onSelect, pattern, rhythmName }: Props) {
  const { t } = useApp();
  return (
    <ul className="flex flex-col gap-2">
      {findings.map((f) => {
        const active = activeId === f.id;
        return (
          <li key={f.id}>
            <button
              type="button"
              onClick={() => onSelect(f.id)}
              aria-pressed={active}
              className={`w-full rounded-xl border p-3 text-start text-sm ${
                active ? "border-accent bg-raised" : "border-line bg-surface hover:bg-raised"
              }`}
            >
              {f.kind === "kasr" && (
                <>
                  <p className="font-semibold">{t.panel.kasrPossible}</p>
                  <p className="text-muted">
                    {rhythmName ? (
                      <>
                        {t.panel.rhythmNameLabel}: <bdi>{rhythmName}</bdi>
                      </>
                    ) : (
                      <>
                        {t.panel.patternLabel}: {pattern && pattern !== "undetermined" ? pattern : t.panel.patternUndetermined}
                      </>
                    )}
                    {" · "}
                    {t.panel.referenceLabel}: <bdi>{f.referenceId}</bdi>
                  </p>
                  {typeof f.confidence === "number" && (
                    <p className="text-muted">
                      {t.panel.confidence}: {Math.round(f.confidence * 100)}%
                    </p>
                  )}
                  {f.noteCode && (
                    <p className="text-muted">
                      {t.panel.noteCode}: <bdi>{f.noteCode}</bdi>
                    </p>
                  )}
                </>
              )}
              {f.kind === "reference" && <p className="font-semibold">{t.highlight.reference}</p>}
              {f.kind === "rawi" && (
                <p className="font-semibold">
                  {fmt(t.panel.baytLabel, { n: (f.baytIndex ?? 0) + 1 })}:{" "}
                  {f.consistent === false ? t.panel.rawiInconsistent : f.consistent ? t.panel.rawiConsistent : "—"}
                </p>
              )}
              {f.kind === "normalise" && (
                <p>
                  <bdi>{f.from}</bdi> ← <bdi>{f.to}</bdi> <span className="text-muted">({f.ruleId})</span>
                </p>
              )}
              {f.kind === "pronounce" && (
                <p>
                  {t.highlight.pronounce} <span className="text-muted">({f.ruleId})</span>
                </p>
              )}
              {f.kind === "search" && (
                <p>
                  {t.workspace.corpusId}: <bdi>{f.corpusId}</bdi>
                </p>
              )}
            </button>
          </li>
        );
      })}
    </ul>
  );
}
