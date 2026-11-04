import { Fragment, useEffect, useMemo, useRef } from "react";
import { splitByMarks, lineStarts, type Mark } from "../lib/spans";

interface Props {
  value: string;
  onChange: (v: string) => void;
  marks: Mark[];
  /** Offsets where an ʿajuz starts: the ṣadr/ʿajuz boundary is drawn there. */
  boundaries: number[];
  activeId: string | null;
  onSelectMark: (id: string | null) => void;
  placeholder: string;
  ariaLabel: string;
  lineLabel: (n: number) => string;
}

/**
 * Overlay editor: a transparent <textarea> over a mirrored highlight layer. The mirror renders the exact text
 * (no stripping, no normalising) so engine offsets land on the characters the poet typed. The textarea has no
 * autocomplete, no suggestion and no replacement of its own.
 */
export function VerseCanvas({ value, onChange, marks, boundaries, activeId, onSelectMark, placeholder, ariaLabel, lineLabel }: Props) {
  const mirrorRef = useRef<HTMLDivElement>(null);
  const pieces = useMemo(() => splitByMarks(value, marks, boundaries), [value, marks, boundaries]);
  const boundarySet = useMemo(() => new Set(boundaries), [boundaries]);
  const lines = useMemo(() => lineStarts(value).length, [value]);

  useEffect(() => {
    if (!activeId) return;
    const el = mirrorRef.current?.querySelector<HTMLElement>(`[data-mark~="${CSS.escape(activeId)}"]`);
    el?.scrollIntoView({ block: "center", inline: "center", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }, [activeId]);

  const pick = (e: { currentTarget: HTMLTextAreaElement }) => {
    const pos = e.currentTarget.selectionStart;
    if (e.currentTarget.selectionEnd !== pos) return;
    const hit = marks.find((m) => pos >= m.span.start && pos < m.span.end);
    onSelectMark(hit ? hit.id : null);
  };

  return (
    <div className="flex max-h-[60vh] min-h-[16rem] overflow-auto rounded-2xl border border-line bg-surface">
      <ol aria-hidden className="verse select-none border-e border-line bg-raised px-3 text-center text-sm text-muted" style={{ fontFamily: "inherit", fontSize: "0.9rem" }}>
        {Array.from({ length: Math.max(lines, 1) }, (_, i) => (
          <li key={i} title={lineLabel(i + 1)} style={{ lineHeight: "2.6rem", height: "2.6rem" }}>
            {i + 1}
          </li>
        ))}
      </ol>
      <div className="relative flex-1 min-w-0">
        <div ref={mirrorRef} aria-hidden className="verse px-4" style={{ whiteSpace: "pre", lineHeight: "2.6rem", minHeight: "100%" }}>
          {pieces.map((p) => (
            <Fragment key={p.start}>
              {boundarySet.has(p.start) && <span className="mx-1 inline-block h-[1.2em] border-s-2 border-line align-middle" />}
              {p.kinds.length === 0 ? (
                p.text
              ) : (
                <span
                  data-mark={p.markIds.join(" ")}
                  className={`hl ${p.kinds.map((k) => `hl-${k}`).join(" ")} ${
                    activeId && p.markIds.includes(activeId) ? "hl-active" : ""
                  }`}
                >
                  {p.text}
                </span>
              )}
            </Fragment>
          ))}
          {"​"}
          {value.endsWith("\n") ? "\n" : ""}
        </div>
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onClick={pick}
          onKeyUp={pick}
          placeholder={placeholder}
          aria-label={ariaLabel}
          wrap="off"
          spellCheck={false}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="off"
          dir="auto"
          className="verse absolute inset-0 h-full w-full resize-none overflow-hidden bg-transparent px-4 text-transparent caret-[rgb(var(--ink))] placeholder:text-muted focus:outline-none"
          style={{ whiteSpace: "pre", lineHeight: "2.6rem" }}
        />
      </div>
    </div>
  );
}
