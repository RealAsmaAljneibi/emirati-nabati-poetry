import { useApp } from "../app/AppContext";
import type { Status } from "../registry/types";

const TONE: Record<Status, string> = {
  phase1: "bg-ok/20 text-ink border-ok",
  owner_call: "bg-warn/20 text-ink border-warn",
  capstone: "bg-accent/20 text-ink border-accent",
  later: "bg-raised text-muted border-line",
};

export function StatusBadge({ status, openDecision }: { status: Status; openDecision?: boolean }) {
  const { t } = useApp();
  const base = "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold";
  return (
    <span className="inline-flex flex-wrap gap-1.5">
      <span className={`${base} ${TONE[status]}`}>{t.status[status]}</span>
      {openDecision && <span className={`${base} border-line bg-raised text-ink`}>{t.status.openDecision}</span>}
    </span>
  );
}
