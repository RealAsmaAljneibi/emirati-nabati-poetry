import type { ReactNode } from "react";

export function EmptyState({ children, tone = "plain" }: { children: ReactNode; tone?: "plain" | "warn" }) {
  return (
    <div
      role="status"
      className={`rounded-xl border border-dashed p-4 text-sm ${tone === "warn" ? "border-warn" : "border-line"} bg-raised/50`}
    >
      {children}
    </div>
  );
}
