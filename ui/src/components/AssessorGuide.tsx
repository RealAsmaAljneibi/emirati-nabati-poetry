import { useState } from "react";
import { ChevronDown, Columns2, MousePointerClick, Play, Scale, Search } from "lucide-react";
import { pick, useApp } from "../app/AppContext";
import type { ExampleResult } from "../engine/types";

export type GuideTool = "insert" | "scale" | "lookup";

interface Props {
  /** Loads a real corpus poem from the local engine (/example) into a tool and runs it. */
  onTry: (tool: GuideTool, ex: ExampleResult) => void;
}

const STEPS: { tool: GuideTool; icon: typeof Scale; ar: string; en: string; stepsAr: string[]; stepsEn: string[] }[] = [
  {
    tool: "insert",
    icon: Columns2,
    ar: "١ أدخل قصيدة",
    en: "1 Insert a poem",
    stepsAr: [
      "يُحمَّل نص قصيدة من المدوّنة فقرةً واحدة بلا فواصل.",
      "يقسّمها المحرّك (/segment) إلى صدر وعجز من القافيتين والإيقاع.",
      "مرّر على أي بيت لفحصه في الميزان أو للبحث عنه.",
    ],
    stepsEn: [
      "A corpus poem is loaded as one paragraph with no separators.",
      "The engine (/segment) splits it into sadr and ajuz from the two rhymes and the pattern.",
      "Hover any line to send it to the scale or the lookup.",
    ],
  },
  {
    tool: "scale",
    icon: Scale,
    ar: "٢ الميزان الشعري",
    en: "2 Poetic scale",
    stepsAr: [
      "يضيف نموذج القراءة (/pronounce) الحركات باللهجة الإماراتية.",
      "عدّل أي حركة إن شئت، ثم اضغط «تأكيد وحفظ»؛ يُحفظ تصحيحك للتدريب.",
      "يعيد المحرّك (/rhythm) الرموز / و0، النبضات مع زر الاستماع، نسبة السلامة، وموضع الكسر.",
    ],
    stepsEn: [
      "The reading model (/pronounce) adds the Emirati vowel marks.",
      "Edit any mark if you wish, then press “Confirm and save”; your correction is kept for training.",
      "The engine (/rhythm) returns the / and 0 symbols, the beats with a play button, the sound score and where a break sits.",
    ],
  },
  {
    tool: "lookup",
    icon: Search,
    ar: "٣ ابحث عن بيت",
    en: "3 Look up a verse",
    stepsAr: [
      "يُبحث بشطر من المدوّنة بالبحث الهجين (/retrieve).",
      "اضغط أي بطاقة لفتح القصيدة كاملة (/poem).",
      "في اللوحة: قصة القصيدة والقصائد المرتبطة بها؛ اضغط أيّاً منها للتنقل.",
    ],
    stepsEn: [
      "A corpus hemistich is searched with the hybrid search (/retrieve).",
      "Click any card to open the whole poem (/poem).",
      "In the panel: the poem's story and its linked poems; click one to follow the exchange.",
    ],
  },
];

/** A guide for assessors: every tool can be tried with one click, no typing. */
export function AssessorGuide({ onTry }: Props) {
  const { lang, engine } = useApp();
  const [open, setOpen] = useState(true);
  const [busy, setBusy] = useState<GuideTool | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const tryIt = async (tool: GuideTool) => {
    setBusy(tool);
    setMsg(null);
    const r = await engine.example();
    setBusy(null);
    if (r.status === "ok") onTry(tool, r.data);
    else setMsg(r.messageCode);
  };

  return (
    <section className="mb-6 rounded-2xl border-2 border-accent p-4">
      <button type="button" onClick={() => setOpen((o) => !o)} className="flex w-full items-center justify-between gap-2 text-start">
        <span className="inline-flex items-center gap-2 text-lg font-semibold">
          <MousePointerClick size={20} aria-hidden />
          {pick(lang, "دليل الاستخدام للمقيّمين: جرّب كل أداة بنقرة، بلا كتابة", "Guide for assessors: try each tool with one click, no typing")}
        </span>
        <ChevronDown size={18} aria-hidden className={open ? "rotate-180" : ""} />
      </button>
      {open && (
        <>
          <p className="mt-2 text-sm text-muted">
            {pick(
              lang,
              "كل زر يحمّل قصيدة حقيقية عشوائية من المدوّنة المحلية ويشغّل الأداة. اضغطه مرة أخرى لقصيدة أخرى.",
              "Each button loads a random real poem from the local corpus and runs the tool. Press it again for another poem.",
            )}
          </p>
          <ol className="mt-4 grid gap-3 md:grid-cols-3">
            {STEPS.map(({ tool, icon: Icon, ar, en, stepsAr, stepsEn }) => (
              <li key={tool} className="flex flex-col rounded-xl border border-line p-3">
                <p className="mb-2 inline-flex items-center gap-2 font-semibold">
                  <Icon size={16} aria-hidden />
                  {pick(lang, ar, en)}
                </p>
                <ol className="mb-3 list-decimal space-y-1 ps-5 text-sm">
                  {(lang === "ar" ? stepsAr : stepsEn).map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ol>
                <button
                  type="button"
                  onClick={() => void tryIt(tool)}
                  disabled={busy !== null}
                  className="mt-auto inline-flex items-center justify-center gap-2 rounded-lg bg-accent px-3 py-2 font-semibold text-accent-ink disabled:opacity-50"
                >
                  <Play size={14} aria-hidden />
                  {busy === tool ? pick(lang, "جارٍ التحميل…", "Loading…") : pick(lang, "جرّب بمثال", "Try an example")}
                </button>
              </li>
            ))}
          </ol>
          {msg && <p className="mt-3 rounded-lg border border-warn p-3 text-sm">{msg}</p>}
        </>
      )}
    </section>
  );
}
