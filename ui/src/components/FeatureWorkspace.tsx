import { useCallback, useMemo, useState } from "react";
import { Eraser, Play } from "lucide-react";
import { useApp } from "../app/AppContext";
import type { Feature } from "../registry/types";
import { fmt } from "../i18n";
import type { AnyResult, RetrieveMethod, SegmentResult } from "../engine/types";
import { findingsOf, flagsOf, marksOf } from "../lib/marks";
import { runFeature } from "../lib/runFeature";
import { loadDevFixtures, type DevFixture } from "../engine/devFixtures";
import { VerseCanvas } from "./VerseCanvas";
import { SidePanel } from "./SidePanel";
import { FindingsList } from "./FindingsList";
import { FragmentSearch } from "./FragmentSearch";
import { HitsList } from "./HitsList";
import { PronunciationPair } from "./PronunciationPair";
import { EmptyState } from "./EmptyState";
import { BeatStrip } from "./BeatStrip";

type Phase = "idle" | "analysing" | "unavailable" | "error" | "done";

interface Props {
  tool: Feature;
  /** The canvas text is shared across the tabs of a bucket, so the poet pastes once. */
  text: string;
  onText: (v: string) => void;
}

/** The working view of one live feature. Mounted with key = feature id, so a tab switch clears the result. */
export function FeatureWorkspace({ tool, text, onText }: Props) {
  const { t, engine } = useApp();
  const [method, setMethod] = useState<"bm25" | "embedding" | "both">("both");
  const [phase, setPhase] = useState<Phase>("idle");
  const [messageCode, setMessageCode] = useState<string | null>(null);
  const [result, setResult] = useState<AnyResult | null>(null);
  const [segmentResult, setSegmentResult] = useState<SegmentResult | null>(null);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [letterStates, setLetterStates] = useState(false);
  const [fixture, setFixture] = useState<DevFixture | null>(null);

  const isFragment = tool.engineId === "retrieve" && tool.mode === "fragment"; // query field instead of the editor
  const isDuplicates = tool.engineId === "retrieve" && tool.mode === "duplicates";
  const isRhythm = tool.engineId === "rhythm" || tool.engineId === "rhythm_rhyme";
  const devFixtures = useMemo(() => loadDevFixtures(), []);

  const findings = useMemo(() => findingsOf(result), [result]);
  const marks = useMemo(() => (isFragment ? [] : marksOf(findings)), [findings, isFragment]);
  const boundaries = useMemo(
    () => segmentResult?.abyat.flatMap((b) => (b.ajuz ? [b.ajuz.span.start] : [])) ?? [],
    [segmentResult],
  );
  const flags = useMemo(() => {
    const f = new Set<string>(flagsOf(result));
    segmentResult?.flags.forEach((x) => f.add(x));
    return [...f] as (keyof typeof t.flags)[];
  }, [result, segmentResult, t]);

  const reset = useCallback(() => {
    setPhase("idle");
    setResult(null);
    setSegmentResult(null);
    setActiveId(null);
    setMessageCode(null);
    setFixture(null);
  }, []);

  const analyse = async () => {
    setPhase("analysing");
    setActiveId(null);
    const searchMethod: RetrieveMethod = method;
    const out = await runFeature(engine, tool, text, searchMethod);
    if (out.status === "ok") {
      setResult(out.result);
      setSegmentResult(out.segment);
      setPhase("done");
    } else {
      setResult(null);
      setSegmentResult(null);
      setMessageCode(out.messageCode);
      setPhase(out.status);
    }
  };

  const loadFixture = (name: string) => {
    const fx = devFixtures.find((f) => f.name === name);
    if (!fx) return reset();
    setFixture(fx);
    onText(fx.text);
    setResult(fx.result);
    setSegmentResult(null);
    setPhase("done");
  };

  const issues = findings.filter(
    (f) => f.kind === "kasr" || (f.kind === "rawi" && f.consistent === false) || f.kind === "normalise" || f.kind === "pronounce",
  );
  const pattern = result?.kind === "rhythm" ? result.data.pattern : result?.kind === "rhythm_rhyme" ? result.rhythm.pattern : undefined;
  const rhythmName = result?.kind === "rhythm" ? result.data.rhythmName : result?.kind === "rhythm_rhyme" ? result.rhythm.rhythmName : undefined;
  const rhythmData = result?.kind === "rhythm" ? result.data : result?.kind === "rhythm_rhyme" ? result.rhythm : null;
  const hits = result?.kind === "retrieve" ? result.data.hits : null;
  const sources = hits ? [...new Set(hits.map((h) => h.sourceId))] : [];

  const statusBlock = (() => {
    if (phase === "analysing")
      return (
        <div aria-live="polite" aria-busy className="flex flex-col gap-2">
          <p className="text-sm text-muted">{t.states.analysing}</p>
          {[80, 60, 70].map((w) => <div key={w} className="skeleton h-5" style={{ width: `${w}%` }} />)}
        </div>
      );
    if (phase === "unavailable" || phase === "error") {
      const msg = (messageCode && (t.messageCodes as Record<string, string>)[messageCode]) || (phase === "error" ? t.states.error : t.states.unavailable);
      return <EmptyState tone="warn">{msg}</EmptyState>;
    }
    if (phase === "idle") return <EmptyState>{isFragment ? t.states.emptyQuery : t.states.empty}</EmptyState>;
    return null;
  })();

  const findingsView = (
    <div className="flex flex-col gap-3">
      {flags.filter((f) => f !== "low_confidence").map((f) => <EmptyState key={f} tone="warn">{t.flags[f]}</EmptyState>)}
      {flags.includes("low_confidence") && <EmptyState tone="warn">{t.states.lowConfidence}</EmptyState>}
      {statusBlock}
      {phase === "done" && !hits && issues.length === 0 && <EmptyState>{t.states.noFindings}</EmptyState>}
      {phase === "done" && findings.length > 0 && !hits && (
        <FindingsList findings={findings} activeId={activeId} onSelect={setActiveId} pattern={pattern} rhythmName={rhythmName} />
      )}
      {phase === "done" && hits && <HitsList hits={hits} activeId={activeId} onSelect={setActiveId} />}
    </div>
  );

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      {fixture && (
        <div role="alert" className="fixed inset-x-0 top-0 z-50 bg-warn px-4 py-2 text-center font-semibold text-bg">
          {t.devBanner}
        </div>
      )}
      <section className="flex min-w-0 flex-1 flex-col gap-3 pb-16 lg:pb-0">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={analyse}
            disabled={!text.trim() || phase === "analysing"}
            className="inline-flex items-center gap-2 rounded-lg bg-accent px-4 py-2 font-semibold text-accent-ink disabled:opacity-50"
          >
            <Play size={16} aria-hidden />
            {t.workspace.analyse}
          </button>
          <button type="button" onClick={() => { onText(""); reset(); }} className="inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 hover:bg-raised">
            <Eraser size={16} aria-hidden />
            {t.workspace.clear}
          </button>
          {isRhythm && (
            <button
              type="button"
              aria-pressed={letterStates}
              onClick={() => setLetterStates((v) => !v)}
              className={`rounded-lg border px-3 py-2 ${letterStates ? "border-accent bg-raised" : "border-line"}`}
            >
              {t.workspace.letterStates}
            </button>
          )}
        </div>

        {(isRhythm || tool.engineId === "rhyme") && <p className="text-sm text-muted">{t.workspace.heritageNote}</p>}
        {(isDuplicates || tool.engineId === "similarity") && <p className="text-sm text-muted">{t.workspace.evidenceNote}</p>}

        {isFragment ? (
          <FragmentSearch
            query={text}
            onQuery={onText}
            method={method}
            onMethod={setMethod}
            onSubmit={analyse}
            hits={hits}
            activeId={activeId}
            onSelect={setActiveId}
          />
        ) : (
          <VerseCanvas
            value={text}
            onChange={onText}
            marks={marks}
            boundaries={boundaries}
            activeId={activeId}
            onSelectMark={setActiveId}
            placeholder={t.workspace.placeholder}
            ariaLabel={t.workspace.editorLabel}
            lineLabel={(n) => fmt(t.workspace.lineNumber, { n })}
          />
        )}

        {import.meta.env.DEV && (
          <label className="flex items-center gap-2 text-sm text-muted">
            {t.dev.toggle}
            <select value={fixture?.name ?? ""} onChange={(e) => loadFixture(e.target.value)} className="rounded border border-line bg-surface px-2 py-1">
              <option value="">{devFixtures.length ? "—" : t.dev.none}</option>
              {devFixtures.map((f) => <option key={f.name} value={f.name}>{f.name}</option>)}
            </select>
          </label>
        )}

        {result?.kind === "pronounce" && <PronunciationPair data={result.data} />}
        {result?.kind === "normalise" && (
          <section className="rounded-xl border border-line bg-surface p-3">
            <h3 className="mb-1 text-sm font-semibold text-muted">{t.highlight.normalise}</h3>
            <p className="verse" style={{ lineHeight: "2.4" }}>{result.data.normalisedText}</p>
          </section>
        )}
        {isDuplicates && hits && hits.length > 0 && (
          <section>
            <h3 className="mb-2 text-sm font-semibold text-muted">{t.workspace.resultsTitle}</h3>
            <HitsList hits={hits} activeId={activeId} onSelect={setActiveId} />
          </section>
        )}
        {rhythmData && rhythmData.hemistichs.some((h) => h.letterStates) && (
          <section className="rounded-xl border border-line bg-surface p-3">
            <h3 className="mb-1 text-sm font-semibold text-muted">{t.beats.title}</h3>
            <p className="mb-2 text-sm text-muted">{t.beats.note}</p>
            <ul className="flex flex-col gap-2">
              {rhythmData.hemistichs.map((h) => (
                <BeatStrip key={h.id} id={h.id} states={h.letterStates ?? ""} reference={rhythmData.referenceHemistichIds.includes(h.id)} consistent={h.consistent} />
              ))}
            </ul>
          </section>
        )}
        {letterStates && rhythmData && (
          <section className="rounded-xl border border-line bg-surface p-3">
            <h3 className="mb-1 text-sm font-semibold text-muted">{t.workspace.letterStates}</h3>
            <ul className="font-mono text-sm" dir="ltr">
              {rhythmData.hemistichs.map((h) => <li key={h.id}><bdi>{h.id}</bdi>: {h.letterStates ?? "—"}</li>)}
            </ul>
          </section>
        )}

        {!isFragment && (
          <div className="flex flex-wrap gap-3 text-xs text-muted" aria-label={t.highlight.legend}>
            {(["kasr", "reference", "rawi", "normalise", "pronounce"] as const).map((k) => (
              <span key={k}><span className={`hl hl-${k} px-1`}>{t.highlight[k]}</span></span>
            ))}
          </div>
        )}
      </section>

      <SidePanel findings={findingsView} hasLexicon={tool.engineId === "lexicon"} sources={sources} explanation={null} />
    </div>
  );
}
