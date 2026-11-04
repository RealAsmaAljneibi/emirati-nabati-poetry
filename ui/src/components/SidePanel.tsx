import { useState, type ReactNode } from "react";
import { PanelBottomOpen, X } from "lucide-react";
import { useApp, pick } from "../app/AppContext";
import type { Explanation } from "../engine/types";
import { SOCRATIC_QUESTIONS } from "../i18n/socratic";
import { EmptyState } from "./EmptyState";

type Tab = "findings" | "explanation" | "lexicon" | "sources";

interface Props {
  findings: ReactNode;
  hasLexicon: boolean;
  sources: string[];
  explanation?: Explanation | null;
}

/** On wide screens an aside on the inline-end side; on phones a bottom sheet. */
export function SidePanel({ findings, hasLexicon, sources, explanation }: Props) {
  const { t, lang } = useApp();
  const [tab, setTab] = useState<Tab>("findings");
  const [open, setOpen] = useState(false);
  const tabs: Tab[] = ["findings", "explanation", ...(hasLexicon ? (["lexicon"] as const) : []), "sources"];
  const safeExplanation = explanation && explanation.verseLeakChecked ? explanation : null;

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed bottom-3 end-3 z-20 inline-flex items-center gap-2 rounded-full bg-accent px-4 py-2 text-accent-ink shadow-lg lg:hidden"
      >
        <PanelBottomOpen size={18} aria-hidden />
        {t.panel.open}
      </button>
      <aside
        aria-label={t.panel.tabs.findings}
        className={`${
          open ? "fixed inset-x-0 bottom-0 z-30 max-h-[70vh] rounded-t-2xl shadow-2xl" : "hidden"
        } overflow-auto border border-line bg-surface p-4 lg:static lg:block lg:max-h-none lg:w-96 lg:shrink-0 lg:rounded-2xl lg:shadow-none`}
      >
        <div className="mb-3 flex items-center justify-between gap-2">
          <div role="tablist" className="flex flex-wrap gap-1">
            {tabs.map((id) => (
              <button
                key={id}
                role="tab"
                aria-selected={tab === id}
                onClick={() => setTab(id)}
                className={`rounded-lg px-3 py-1.5 text-sm ${tab === id ? "bg-accent text-accent-ink" : "hover:bg-raised"}`}
              >
                {t.panel.tabs[id]}
              </button>
            ))}
          </div>
          <button type="button" onClick={() => setOpen(false)} aria-label={t.panel.close} className="rounded p-1 hover:bg-raised lg:hidden">
            <X size={18} aria-hidden />
          </button>
        </div>

        <div role="tabpanel" className="flex flex-col gap-3">
          {tab === "findings" && (
            <>
              {findings}
              {SOCRATIC_QUESTIONS.length > 0 && (
                <div className="rounded-xl bg-raised p-3 text-sm">
                  <p className="mb-1 font-semibold">{t.panel.socraticTitle}</p>
                  <ul className="list-disc ps-5">
                    {SOCRATIC_QUESTIONS.map((q) => (
                      <li key={q.ar}>{pick(lang, q.ar, q.en)}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
          {tab === "explanation" &&
            (safeExplanation ? (
              <div className="text-sm">
                <p>{safeExplanation.text}</p>
                <p className="mt-2 text-muted">{safeExplanation.sourceCorpusIds.join(" · ")}</p>
              </div>
            ) : (
              <EmptyState>{t.panel.explanationEmpty}</EmptyState>
            ))}
          {tab === "lexicon" && <EmptyState>{t.panel.lexiconEmpty}</EmptyState>}
          {tab === "sources" &&
            (sources.length ? (
              <ul className="text-sm">
                {sources.map((s) => (
                  <li key={s}>
                    <bdi>{s}</bdi>
                  </li>
                ))}
              </ul>
            ) : (
              <EmptyState>{t.panel.sourcesEmpty}</EmptyState>
            ))}
        </div>
      </aside>
    </>
  );
}
