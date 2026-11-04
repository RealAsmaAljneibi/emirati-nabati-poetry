import { Hourglass } from "lucide-react";
import type { Feature } from "../registry/types";
import { pick, useApp } from "../app/AppContext";
import { StatusBadge } from "./StatusBadge";

export function LaterPhasePanel({ tool }: { tool: Feature }) {
  const { t, lang } = useApp();
  const when =
    tool.status === "owner_call"
      ? t.later.owner_call
      : tool.status === "capstone"
        ? tool.openDecision
          ? t.later.capstoneOpen
          : t.later.capstone
        : t.later.later;
  const engine = tool.engineId === "none" ? t.later.noEngine : t.engines[tool.engineId];
  return (
    <section className="mx-auto max-w-xl rounded-2xl border border-line bg-surface p-6">
      <Hourglass className="mb-3 text-accent" size={30} aria-hidden />
      <h2 className="text-xl font-semibold">{pick(lang, tool.nameAr, tool.nameEn)}</h2>
      <p className="mb-3 text-sm text-muted" lang={lang === "ar" ? "en" : "ar"}>
        {pick(lang, tool.nameEn, tool.nameAr)}
      </p>
      <p className="mb-3">{pick(lang, tool.descriptionAr, tool.descriptionEn)}</p>
      <p className="mb-1 text-sm">
        <strong>{t.later.engineLabel}: </strong>
        {engine}
      </p>
      <div className="my-3">
        <StatusBadge status={tool.status} openDecision={tool.openDecision} />
      </div>
      <p className="font-semibold">{when}</p>
    </section>
  );
}
