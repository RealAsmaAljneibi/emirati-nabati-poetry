import { useEffect, useState } from "react";
import { ArrowLeftRight, BookOpen, MessagesSquare, Search, X } from "lucide-react";
import { pick, useApp } from "../app/AppContext";
import type { PoemResult, PoemStory, RelatedPoem, RetrieveResult } from "../engine/types";
import { TwoColumnPoem } from "./TwoColumnPoem";

interface Props {
  query: string;
  onQuery: (v: string) => void;
  /** Bumped by the other sections to run the search at once. */
  autoRun: number;
}

type Hit = RetrieveResult["hits"][number];

const RELATION: Record<string, [string, string]> = {
  replies_to: ["ردّ على", "Replies to"],
  replies_to_by: ["ردّت عليها", "Answered by"],
  emulates: ["مجاراة لـ", "Emulates"],
  emulates_by: ["جاراها", "Emulated by"],
  follows_up: ["تكملة لـ", "Follows up"],
  follows_up_by: ["تبعتها", "Followed by"],
  same_exchange: ["من المساجلة نفسها", "Same exchange"],
};

const STORY: Record<keyof PoemStory, [string, string]> = {
  section: ["القسم في الكتاب", "Book section"],
  exchange_type: ["نوع المساجلة", "Exchange type"],
  relationship: ["العلاقة", "Relationship"],
  addressee: ["موجّهة إلى", "Addressed to"],
};

/** Look up a verse: hybrid search (/retrieve) gives poem cards; a card opens the whole poem (/poem) with its linked poems and story. */
export function LookupVerse({ query, onQuery, autoRun }: Props) {
  const { lang, engine } = useApp();
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [hits, setHits] = useState<Hit[] | null>(null);
  const [open, setOpen] = useState<PoemResult | null>(null);

  const run = async (q = query) => {
    if (!q.trim()) return;
    setBusy(true);
    setMsg(null);
    const r = await engine.retrieve(q, "both");
    setBusy(false);
    if (r.status !== "ok") return setMsg(r.messageCode);
    setHits(r.data.hits);
  };

  useEffect(() => {
    if (autoRun) void run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoRun]);

  const openPoem = async (id: string) => {
    const r = await engine.poem(id);
    if (r.status === "ok") setOpen(r.data);
    else setMsg(r.messageCode);
  };

  const top = hits?.[0]?.score || 1;

  return (
    <div className="grid gap-5">
      <form
        className="flex flex-wrap gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          void run();
        }}
      >
        <input
          dir="rtl"
          lang="ar"
          value={query}
          onChange={(e) => onQuery(e.target.value)}
          placeholder={pick(lang, "اكتب شطراً أو جزءاً منه، أو كلمات تتذكرها…", "Type a hemistich, part of one, or words you remember…")}
          className="min-w-0 flex-1 rounded-lg border border-line bg-raised p-3 text-lg"
        />
        <button
          type="submit"
          disabled={!query.trim() || busy}
          className="inline-flex items-center gap-2 rounded-lg bg-accent px-4 py-2 font-semibold text-accent-ink disabled:opacity-50"
        >
          <Search size={16} aria-hidden />
          {busy ? pick(lang, "جارٍ البحث…", "Searching…") : pick(lang, "ابحث", "Look up")}
        </button>
      </form>
      <p className="-mt-3 text-xs text-muted" dir="ltr">
        engine: /retrieve (hybrid BM25 + e5 embeddings) · /poem
      </p>

      {msg && <p className="rounded-lg border border-warn p-3 text-sm">{msg}</p>}
      {hits && hits.length === 0 && <p className="text-muted">{pick(lang, "لا نتائج.", "No results.")}</p>}

      {hits && hits.length > 0 && (
        <ul className="grid gap-3 md:grid-cols-2">
          {hits.map((h) => (
            <li key={h.corpusId}>
              <button
                type="button"
                onClick={() => void openPoem(h.corpusId)}
                className="w-full rounded-xl border border-line p-4 text-start transition hover:border-accent hover:shadow"
              >
                <div className="mb-1 flex items-start justify-between gap-2">
                  <span className="font-semibold">{h.title || h.corpusId}</span>
                  <span className="shrink-0 text-xs text-muted">{h.corpusId}</span>
                </div>
                <p className="text-sm text-muted">
                  {h.poet}
                  {h.sourceRef ? ` · ${h.sourceRef}` : ""}
                  {h.nAbyat ? ` · ${pick(lang, `${h.nAbyat} أبيات`, `${h.nAbyat} lines`)}` : ""}
                </p>
                {h.firstBayt && (
                  <div className="my-2">
                    <TwoColumnPoem abyat={[h.firstBayt]} compact />
                  </div>
                )}
                <div className="mt-2 h-1.5 w-full overflow-hidden rounded bg-line" title={`score ${h.score}`}>
                  <div className="h-full bg-accent" style={{ width: `${Math.max(6, (100 * h.score) / top)}%` }} />
                </div>
                <div className="mt-2 flex flex-wrap gap-2 text-xs">
                  {(h.related?.length ?? 0) > 0 && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-raised px-2 py-0.5">
                      <MessagesSquare size={12} aria-hidden />
                      {pick(lang, `${h.related!.length} قصائد مرتبطة`, `${h.related!.length} linked poems`)}
                    </span>
                  )}
                  {h.story && Object.keys(h.story).length > 0 && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-raised px-2 py-0.5">
                      <BookOpen size={12} aria-hidden />
                      {pick(lang, "قصتها متاحة", "Story available")}
                    </span>
                  )}
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}

      {open && <PoemPanel poem={open} onClose={() => setOpen(null)} onOpen={(id) => void openPoem(id)} />}
    </div>
  );
}

function PoemPanel({ poem, onClose, onOpen }: { poem: PoemResult; onClose: () => void; onOpen: (id: string) => void }) {
  const { lang } = useApp();
  const story = Object.entries(poem.story) as [keyof PoemStory, string][];
  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/40" onClick={onClose} role="presentation">
      <aside
        role="dialog"
        aria-label={poem.title}
        className="h-full w-full max-w-3xl overflow-y-auto bg-[rgb(var(--bg))] p-6 shadow-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <header className="mb-4 flex items-start justify-between gap-3">
          <div>
            <h3 className="text-2xl font-semibold">{poem.title || poem.corpusId}</h3>
            <p className="text-muted">
              {poem.poet} · {poem.sourceRef} · {poem.corpusId}
            </p>
          </div>
          <button type="button" onClick={onClose} aria-label={pick(lang, "إغلاق", "Close")} className="rounded p-2 hover:bg-raised">
            <X size={18} aria-hidden />
          </button>
        </header>

        {(story.length > 0 || poem.related.length > 0) && (
          <section className="mb-5 grid gap-3 md:grid-cols-2">
            {story.length > 0 && (
              <div className="rounded-xl border border-line p-3">
                <p className="mb-2 inline-flex items-center gap-1 font-semibold">
                  <BookOpen size={14} aria-hidden />
                  {pick(lang, "قصة القصيدة", "The poem's story")}
                </p>
                <dl className="grid gap-1 text-sm">
                  {story.map(([k, v]) => (
                    <div key={k} className="flex gap-2">
                      <dt className="text-muted">{pick(lang, STORY[k][0], STORY[k][1])}:</dt>
                      <dd>{v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            )}
            {poem.related.length > 0 && (
              <div className="rounded-xl border border-line p-3">
                <p className="mb-2 inline-flex items-center gap-1 font-semibold">
                  <ArrowLeftRight size={14} aria-hidden />
                  {pick(lang, "القصائد المرتبطة", "Linked poems")}
                </p>
                <ul className="grid gap-1">
                  {poem.related.map((r: RelatedPoem) => (
                    <li key={r.corpusId + r.relation}>
                      <button type="button" onClick={() => onOpen(r.corpusId)} className="w-full rounded-md p-1 text-start text-sm hover:bg-raised">
                        <span className="text-muted">{pick(lang, ...(RELATION[r.relation] ?? [r.relation, r.relation]))}: </span>
                        <span className="font-semibold">{r.title || r.corpusId}</span>
                        <span className="text-muted"> · {r.poet}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>
        )}

        <TwoColumnPoem abyat={poem.abyat} />
      </aside>
    </div>
  );
}
