import { useEffect, useState } from "react";
import { CheckCircle2, GraduationCap, Lightbulb, PenLine, RotateCcw, Sparkles, TriangleAlert } from "lucide-react";
import { pick, useApp } from "../app/AppContext";
import type { RhythmResult } from "../engine/types";
import { BeatStrip } from "./BeatStrip";

interface Props {
  text: string;
  onText: (v: string) => void;
  /** Bumped by the guide: add the vowel marks at once. */
  autoRun?: number;
}

type Step = "write" | "edit" | "result";

const primary =
  "inline-flex items-center gap-2 rounded-lg bg-accent px-4 py-2 font-semibold text-accent-ink disabled:opacity-50";
const btn = "inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm hover:border-accent";

/**
 * The poetic scale, in three steps: 1 write the line; 2 the reading model adds the vowel marks (/pronounce) and the poet edits them;
 * 3 on confirm the rhythm engine (/rhythm) returns the prosody symbols, the beats, a sound-or-break verdict per hemistich and where a
 * break sits. Guidance points at the letters; the tool never rewrites the line.
 */
export function PoeticScale({ text, onText, autoRun = 0 }: Props) {
  const { lang, engine } = useApp();
  const [step, setStep] = useState<Step>("write");
  const [reading, setReading] = useState("");
  const [modelReading, setModelReading] = useState("");
  const [teach, setTeach] = useState(true);
  const [saved, setSaved] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [res, setRes] = useState<RhythmResult | null>(null);
  const [scanned, setScanned] = useState("");

  useEffect(() => {
    setStep("write");
    setRes(null);
  }, [text]);

  const addMarks = async () => {
    setBusy(true);
    setMsg(null);
    const r = await engine.pronounce(text);
    setBusy(false);
    if (r.status !== "ok") return setMsg(r.messageCode);
    setReading(r.data.phonetic);
    setModelReading(r.data.phonetic);
    setSaved(null);
    setStep("edit");
  };

  useEffect(() => {
    if (autoRun && text.trim()) void addMarks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoRun]);

  const edited = reading.trim() !== modelReading.trim();

  const confirm = async () => {
    setBusy(true);
    setMsg(null);
    setSaved(null);
    if (teach) {
      const f = await engine.feedback(text, modelReading, reading);
      if (f.status === "ok")
        setSaved(
          pick(
            lang,
            `حُفظت قراءتك (${f.data.changed} شطر معدّل). في قائمة التدريب الآن ${f.data.total} شطراً، تدخل في التدريب القادم.`,
            `Your reading is saved (${f.data.changed} hemistich(s) edited). ${f.data.total} hemistichs now wait for the next training run.`,
          ),
        );
      else setSaved(pick(lang, "تعذّر حفظ التصحيح: ", "Could not save the correction: ") + f.messageCode);
    }
    const r = await engine.rhythm(reading, "full");
    setBusy(false);
    if (r.status !== "ok") return setMsg(r.messageCode);
    setRes(r.data);
    setScanned(reading);
    setStep("result");
  };

  const total = res?.hemistichs.length ?? 0;
  const sound = res?.hemistichs.filter((h) => h.consistent === true).length ?? 0;
  const score = total ? Math.round((100 * sound) / total) : 0;
  const refs = new Set(res?.referenceHemistichIds ?? []);

  const Stepper = (
    <ol className="mb-5 flex flex-wrap gap-2 text-sm">
      {(
        [
          ["write", pick(lang, "١ اكتب البيت", "1 Write the line")],
          ["edit", pick(lang, "٢ راجع الحركات", "2 Check the vowel marks")],
          ["result", pick(lang, "٣ الرموز والإيقاع", "3 Symbols and rhythm")],
        ] as [Step, string][]
      ).map(([s, label]) => (
        <li
          key={s}
          className={`rounded-full px-3 py-1 ${step === s ? "bg-accent text-accent-ink" : "border border-line text-muted"}`}
        >
          {label}
        </li>
      ))}
    </ol>
  );

  return (
    <div>
      {Stepper}

      {step === "write" && (
        <div className="grid gap-3">
          <textarea
            dir="rtl"
            lang="ar"
            rows={3}
            value={text}
            onChange={(e) => onText(e.target.value)}
            placeholder={pick(lang, "اكتب البيت: الصدر في سطر والعجز في سطر…", "Write the line: first hemistich on one row, second on the next…")}
            className="w-full rounded-lg border border-line bg-raised p-3 text-xl leading-loose"
          />
          <div className="flex flex-wrap items-center gap-3">
            <button type="button" className={primary} disabled={!text.trim() || busy} onClick={() => void addMarks()}>
              <Sparkles size={16} aria-hidden />
              {busy ? pick(lang, "النموذج يقرأ…", "The model is reading…") : pick(lang, "أضف الحركات", "Add the vowel marks")}
            </button>
            <span className="text-xs text-muted" dir="ltr">
              engine: /pronounce (reading model)
            </span>
          </div>
        </div>
      )}

      {step === "edit" && (
        <div className="grid gap-3">
          <p className="text-sm text-muted">
            {pick(
              lang,
              "هذه قراءة النموذج باللهجة الإماراتية. عدّل أي حركة أو سكون كما تنطقه أنت، ثم اضغط «تأكيد».",
              "This is the model's Emirati reading. Change any vowel or still mark to how you say it, then press Confirm.",
            )}
          </p>
          <textarea
            dir="rtl"
            lang="ar"
            rows={3}
            value={reading}
            onChange={(e) => setReading(e.target.value)}
            className="w-full rounded-lg border-2 border-accent bg-raised p-3 text-2xl leading-loose"
          />
          <div className="flex flex-wrap items-center gap-3 text-sm">
            <span className={`rounded-full px-3 py-1 ${edited ? "bg-accent text-accent-ink" : "border border-line text-muted"}`}>
              {edited ? pick(lang, "عدّلت قراءة النموذج", "You edited the model's reading") : pick(lang, "قراءة النموذج كما هي", "The model's reading, unchanged")}
            </span>
            {edited && (
              <button type="button" className={btn} onClick={() => setReading(modelReading)}>
                <RotateCcw size={14} aria-hidden />
                {pick(lang, "استرجع قراءة النموذج", "Restore the model's reading")}
              </button>
            )}
          </div>
          <label className="flex items-start gap-2 rounded-lg border border-line p-3 text-sm">
            <input type="checkbox" className="mt-1" checked={teach} onChange={(e) => setTeach(e.target.checked)} />
            <span>
              <span className="inline-flex items-center gap-1 font-semibold">
                <GraduationCap size={14} aria-hidden />
                {pick(lang, "احفظ قراءتي لتدريب النموذج", "Save my reading to train the model")}
              </span>
              <span className="block text-muted">
                {pick(
                  lang,
                  "عند التأكيد تُحفظ قراءتك على جهازك، وتدخل في إعادة التدريب القادمة (make train-with-corrections). لا يتغيّر أي من بيانات المشروع.",
                  "On Confirm your reading is saved on this computer and used in the next retraining (make train-with-corrections). No project dataset is changed.",
                )}
              </span>
            </span>
          </label>
          <div className="flex flex-wrap items-center gap-3">
            <button type="button" className={primary} disabled={!reading.trim() || busy} onClick={() => void confirm()}>
              <CheckCircle2 size={16} aria-hidden />
              {busy
                ? pick(lang, "جارٍ الفحص…", "Checking…")
                : teach
                  ? pick(lang, "تأكيد وحفظ", "Confirm and save")
                  : pick(lang, "تأكيد", "Confirm")}
            </button>
            <button type="button" className={btn} onClick={() => setStep("write")}>
              <PenLine size={16} aria-hidden />
              {pick(lang, "رجوع إلى النص", "Back to the text")}
            </button>
            <span className="text-xs text-muted" dir="ltr">
              engine: {teach ? "/feedback + " : ""}/rhythm
            </span>
          </div>
        </div>
      )}

      {msg && <p className="mt-3 rounded-lg border border-warn p-3 text-sm">{msg}</p>}
      {saved && step === "result" && (
        <p className="mb-4 inline-flex items-center gap-2 rounded-lg border border-accent p-3 text-sm">
          <GraduationCap size={16} aria-hidden />
          {saved}
        </p>
      )}

      {step === "result" && res && (
        <div className="grid gap-5">
          <section className="flex flex-wrap items-center gap-5 rounded-xl border border-line p-4">
            <div
              className="grid h-24 w-24 place-items-center rounded-full text-2xl font-bold"
              style={{
                background: `conic-gradient(rgb(var(--accent)) ${score * 3.6}deg, rgb(var(--line)) 0deg)`,
              }}
              aria-label={`${score}%`}
            >
              <span className="grid h-20 w-20 place-items-center rounded-full bg-[rgb(var(--bg))]">{score}%</span>
            </div>
            <div>
              <p className="text-xl font-semibold">
                {score === 100
                  ? pick(lang, "الإيقاع سليم", "The rhythm is sound")
                  : pick(lang, "في الإيقاع كسر محتمل", "A possible break in the rhythm")}
              </p>
              <p className="text-sm text-muted">
                {pick(lang, `${sound} من ${total} أشطر سليمة`, `${sound} of ${total} hemistichs sound`)}
                {res.rhythmName ? ` · ${res.rhythmName}` : ""}
              </p>
            </div>
          </section>

          <ul className="grid gap-4">
            {res.hemistichs.map((h, i) => {
              const breaks = res.kasr.filter((k) => k.hemistichId === h.id);
              const line = scanned.slice(h.span.start, h.span.end);
              const marks = breaks.map((k) => [k.span.start - h.span.start, k.span.end - h.span.start] as const);
              return (
                <li key={h.id} className={`rounded-xl border p-4 ${h.consistent === false ? "border-warn" : "border-line"}`}>
                  <div className="mb-2 flex items-center justify-between gap-2">
                    <span className="text-sm text-muted">
                      {i % 2 === 0 ? pick(lang, "الصدر", "First hemistich") : pick(lang, "العجز", "Second hemistich")}
                    </span>
                    {h.consistent === true && (
                      <span className="inline-flex items-center gap-1 text-sm text-accent">
                        <CheckCircle2 size={14} aria-hidden />
                        {pick(lang, "سليم", "Sound")}
                      </span>
                    )}
                    {h.consistent === false && (
                      <span className="inline-flex items-center gap-1 text-sm text-warn">
                        <TriangleAlert size={14} aria-hidden />
                        {pick(lang, "كسر محتمل", "Possible break")}
                      </span>
                    )}
                  </div>
                  <p dir="rtl" lang="ar" className="mb-2 text-2xl leading-loose">
                    {highlight(line, marks)}
                  </p>
                  <p dir="ltr" className="mb-2 font-mono text-lg tracking-widest text-muted" title="/ moving letter, 0 still letter">
                    {h.letterStates || "—"}
                  </p>
                  {h.letterStates && (
                    <ul>
                      <BeatStrip id={h.id} states={h.letterStates} reference={refs.has(h.id)} consistent={h.consistent} />
                    </ul>
                  )}
                  {breaks.length > 0 && (
                    <div className="mt-3 rounded-lg bg-raised p-3 text-sm">
                      <p className="mb-1 inline-flex items-center gap-1 font-semibold">
                        <Lightbulb size={14} aria-hidden />
                        {pick(lang, "إرشاد", "Guide")}
                      </p>
                      <ul className="list-disc ps-5">
                        <li>
                          {pick(
                            lang,
                            "الحروف المظلّلة هي موضع خروج الإيقاع عن الشطر المرجعي؛ استمع إلى النبضات وقارنها بالشطر المرجعي.",
                            "The shaded letters are where the beat leaves the reference hemistich; play the beats and compare them with the reference.",
                          )}
                        </li>
                        <li>
                          {pick(
                            lang,
                            "راجع حركة كل حرف مظلّل: هل هو متحرك أم ساكن في نطقك؟ وهل فيه مدّ يُطيل النبضة؟",
                            "Check each shaded letter: is it moving or still as you say it? Is there a long vowel that lengthens the beat?",
                          )}
                        </li>
                        <li>
                          {pick(
                            lang,
                            "إن كان النطق صحيحاً فالكسر في اللفظ نفسه، والقرار لك أو للخبير.",
                            "If the reading is right, the break is in the wording itself; the decision is yours or the expert's.",
                          )}
                        </li>
                        <li className="text-muted" dir="ltr">
                          {breaks.map((b) => b.noteCode).join(", ")}
                        </li>
                      </ul>
                    </div>
                  )}
                </li>
              );
            })}
          </ul>

          <div className="flex flex-wrap gap-2">
            <button type="button" className={btn} onClick={() => setStep("edit")}>
              <PenLine size={16} aria-hidden />
              {pick(lang, "عدّل الحركات وأعد الفحص", "Edit the marks and check again")}
            </button>
          </div>
          <p className="text-xs text-muted">
            {pick(
              lang,
              "/ حرف متحرك، 0 حرف ساكن · ب نبضة قصيرة، – نبضة طويلة · الأداة تشير ولا تعيد كتابة البيت.",
              "/ moving letter, 0 still letter · ب short beat, – long beat · the tool points, it never rewrites the line.",
            )}
          </p>
        </div>
      )}
    </div>
  );
}

function highlight(line: string, marks: readonly (readonly [number, number])[]) {
  if (!marks.length) return line;
  const out: (string | JSX.Element)[] = [];
  let at = 0;
  [...marks]
    .sort((a, b) => a[0] - b[0])
    .forEach(([s, e], i) => {
      const a = Math.max(at, Math.max(0, s));
      const b = Math.min(line.length, e);
      if (a > at) out.push(line.slice(at, a));
      if (b > a) {
        out.push(
          <mark key={i} className="rounded bg-warn/30 px-0.5 underline decoration-warn decoration-wavy">
            {line.slice(a, b)}
          </mark>,
        );
        at = b;
      }
    });
  if (at < line.length) out.push(line.slice(at));
  return out;
}
