import { useEffect, useRef, useState } from "react";
import { Volume2 } from "lucide-react";
import { useApp } from "../app/AppContext";
import { beatGlyph, beatsOf, playBeats } from "../lib/beats";

interface Props {
  id: string;
  states: string;
  reference: boolean;
  consistent: boolean | null;
}

/** One hemistich as heard: its short and long beats, with a button that plays them. Evidence for the ear, never a correction. */
export function BeatStrip({ id, states, reference, consistent }: Props) {
  const { t } = useApp();
  const beats = beatsOf(states);
  const [at, setAt] = useState<number | null>(null);
  const stop = useRef<(() => void) | null>(null);
  useEffect(() => () => stop.current?.(), []);

  const play = () => {
    stop.current?.();
    stop.current = playBeats(beats, setAt);
  };

  return (
    <li className={`flex flex-wrap items-center gap-3 rounded-lg border p-2 ${consistent === false ? "border-warn" : reference ? "border-accent" : "border-line"}`}>
      <button
        type="button"
        onClick={play}
        disabled={!beats.length}
        aria-label={`${t.beats.listen} ${id}`}
        className="inline-flex items-center gap-1 rounded-md border border-line px-2 py-1 text-sm hover:bg-raised disabled:opacity-50"
      >
        <Volume2 size={14} aria-hidden />
        {t.beats.listen}
      </button>
      <bdi className="text-sm text-muted">{id}</bdi>
      {reference && <span className="text-xs text-muted">{t.beats.reference}</span>}
      <span dir="rtl" className="flex flex-wrap gap-1 text-lg" aria-label={t.beats.strip}>
        {beats.map((b, i) => (
          <span
            key={i}
            className={`inline-flex min-w-[1.6rem] justify-center rounded px-1 ${b === "long" ? "font-semibold" : ""} ${at === i ? "bg-accent text-accent-ink" : "bg-raised"}`}
          >
            {beatGlyph(b)}
          </span>
        ))}
      </span>
    </li>
  );
}
