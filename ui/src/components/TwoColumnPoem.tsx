import type { ReactNode } from "react";

interface Props {
  /** Each verse line as [first hemistich, second hemistich or null]. */
  abyat: [string, string | null][];
  /** Optional buttons shown beside each verse line. */
  actions?: (index: number) => ReactNode;
  compact?: boolean;
}

/** The book layout: first hemistich on the right, second on the left, a gap between them, verse lines numbered. */
export function TwoColumnPoem({ abyat, actions, compact }: Props) {
  return (
    <ol dir="rtl" className="space-y-1">
      {abyat.map(([sadr, ajuz], i) => (
        <li
          key={i}
          className={`group grid grid-cols-[2rem_1fr_1fr_auto] items-center gap-x-6 rounded-md px-2 ${compact ? "py-1" : "py-2"} hover:bg-raised`}
        >
          <span className="text-xs text-muted tabular-nums">{i + 1}</span>
          <span lang="ar" className={`text-center ${compact ? "text-base" : "text-xl"} leading-loose`}>
            {sadr}
          </span>
          <span lang="ar" className={`text-center ${compact ? "text-base" : "text-xl"} leading-loose`}>
            {ajuz ?? ""}
          </span>
          <span className="flex gap-1 opacity-60 group-hover:opacity-100">{actions?.(i)}</span>
        </li>
      ))}
    </ol>
  );
}
