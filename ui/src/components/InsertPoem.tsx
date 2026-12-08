import { useEffect, useRef, useState } from "react";
import { Columns2, Scale, Search, Upload } from "lucide-react";
import { pick, useApp } from "../app/AppContext";
import type { SegmentResult } from "../engine/types";
import { TwoColumnPoem } from "./TwoColumnPoem";

interface Props {
  text: string;
  onText: (v: string) => void;
  /** Sends one verse line to the poetic scale or to the lookup. */
  onScale: (bayt: string) => void;
  onLookup: (query: string) => void;
  /** Bumped by the guide: split the current text at once. */
  autoRun?: number;
}

const btn =
  "inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm hover:border-accent disabled:opacity-50";
const primary =
  "inline-flex items-center gap-2 rounded-lg bg-accent px-4 py-2 font-semibold text-accent-ink disabled:opacity-50";

/** Insert a poem: paste or upload, and the segment engine lays it out in two columns. */
export function InsertPoem({ text, onText, onScale, onLookup, autoRun = 0 }: Props) {
  const { lang, engine } = useApp();
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [abyat, setAbyat] = useState<[string, string | null][] | null>(null);
  const [flags, setFlags] = useState<string[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  const layout = async (src = text) => {
    setBusy(true);
    setMsg(null);
    const r = await engine.segment(src);
    setBusy(false);
    if (r.status !== "ok") {
      setAbyat(null);
      setMsg(r.messageCode);
      return;
    }
    const seg: SegmentResult = r.data;
    setFlags(seg.flags);
    setAbyat(
      seg.abyat.map((b) => [
        src.slice(b.sadr.span.start, b.sadr.span.end).trim(),
        b.ajuz ? src.slice(b.ajuz.span.start, b.ajuz.span.end).trim() : null,
      ]),
    );
  };

  useEffect(() => {
    if (autoRun) void layout();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoRun]);

  const onFile = async (f: File | undefined) => {
    if (!f) return;
    const body = await f.text();
    onText(body);
    void layout(body);
  };

  return (
    <div className="grid gap-6">
      <div className="grid gap-3">
        <textarea
          dir="rtl"
          lang="ar"
          value={text}
          onChange={(e) => onText(e.target.value)}
          rows={7}
          placeholder={pick(lang, "الصق القصيدة بأي شكل، حتى فقرة واحدة، أو ارفع ملفاً نصياً. يعرف النظام الصدر والعجز من القافية والإيقاع.", "Paste the poem in any form, even one paragraph, or upload a text file. The system finds the sadr and ajuz from the rhyme and the pattern.")}
          className="w-full rounded-lg border border-line bg-raised p-3 text-lg leading-loose"
        />
        <div className="flex flex-wrap gap-2">
          <button type="button" className={primary} disabled={!text.trim() || busy} onClick={() => void layout()}>
            <Columns2 size={16} aria-hidden />
            {busy ? pick(lang, "جارٍ التقسيم…", "Splitting…") : pick(lang, "قسّم إلى صدر وعجز", "Split into sadr and ajuz")}
          </button>
          <button type="button" className={btn} onClick={() => fileRef.current?.click()}>
            <Upload size={16} aria-hidden />
            {pick(lang, "رفع ملف (.txt)", "Upload a file (.txt)")}
          </button>
          <input
            ref={fileRef}
            type="file"
            accept=".txt,text/plain"
            className="hidden"
            onChange={(e) => void onFile(e.target.files?.[0])}
          />
        </div>
        <p className="text-xs text-muted" dir="ltr">
          engine: /segment
        </p>
      </div>

      {msg && <p className="rounded-lg border border-warn p-3 text-sm">{pick(lang, "تعذّر الترتيب: ", "Could not arrange: ")}{msg}</p>}

      {abyat && (
        <section className="rounded-xl border border-line p-4">
          <header className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
            <h3 className="font-semibold">
              {pick(lang, `${abyat.length} بيتاً`, `${abyat.length} verse lines`)}
            </h3>
            {flags.length > 0 && (
              <span className="text-xs text-muted">
                {pick(lang, "تنبيه: ", "Note: ")}
                {flags.join(", ")}
              </span>
            )}
          </header>
          <TwoColumnPoem
            abyat={abyat}
            actions={(i) => (
              <>
                <button
                  type="button"
                  title={pick(lang, "افحص هذا البيت في الميزان", "Check this line on the poetic scale")}
                  aria-label={pick(lang, "الميزان", "Scale")}
                  className="rounded p-1 hover:bg-line"
                  onClick={() => onScale([abyat[i][0], abyat[i][1] ?? ""].join("\n").trim())}
                >
                  <Scale size={16} aria-hidden />
                </button>
                <button
                  type="button"
                  title={pick(lang, "ابحث عن هذا البيت", "Look up this line")}
                  aria-label={pick(lang, "بحث", "Look up")}
                  className="rounded p-1 hover:bg-line"
                  onClick={() => onLookup(abyat[i][0])}
                >
                  <Search size={16} aria-hidden />
                </button>
              </>
            )}
          />
          <p className="mt-3 text-xs text-muted">
            {pick(
              lang,
              "مرّر على أي بيت: ⚖ يفحصه في الميزان، و🔍 يبحث عنه في المدوّنة.",
              "Hover any line: the scale icon checks it, the search icon looks it up in the corpus.",
            )}
          </p>
        </section>
      )}
    </div>
  );
}
