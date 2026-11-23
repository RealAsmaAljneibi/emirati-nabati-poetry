#!/usr/bin/env python3
"""
segment_score.py - O1 segmentation scored against DS12 (data/ds12/segmentation.jsonl), plan item 2.
Segmenter: src/emirati_poetry/segment.py (rules only). Metrics (EVALUATION_PROTOCOL §4.1): headline WindowDiff (with Pk); also boundary F1
(exact and +-2 characters) for hemistich and verse-line boundaries, and hemistich exact match (every hemistich of a document right).
The DS12 gold is DS01's own line structure, so the book layout is partly what the extractor wrote: the transcripts (the 20 documents
whose layout was typed by hand) are the honest test of the rules, and are reported on their own.
Splits are DS01's. Rules are developed on train + val documents only; the test documents are scored once with --final.
Usage: python pipeline/eval/segment_score.py [--final]
"""
import argparse, collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import metrics, report, lib
from common import ROOT
from emirati_poetry.segment import segment


def score_doc(d):
    n = len(d["raw_text"]); pred = segment(d["raw_text"], d["source_type"])
    g = {t: [b["offset"] for b in d["boundaries"] if b["type"] == t] for t in ("hemistich", "bayt")}
    p = {t: [b["offset"] for b in pred if b["type"] == t] for t in ("hemistich", "bayt")}
    allg, allp = sorted(set(g["hemistich"]) | set(g["bayt"])), sorted(set(p["hemistich"]) | set(p["bayt"]))
    out = {"n": n, "wd": metrics.window_diff(n, allg, allp), "pk": metrics.pk(n, allg, allp), "exact": sorted(g["hemistich"]) == sorted(p["hemistich"])}
    for t in ("hemistich", "bayt"):
        for tol in (0, 2):
            out[f"{t}_f1_{tol}"] = metrics.boundary_prf(g[t], p[t], tol)
    return out


def mean(rs, key):
    xs = [r[key] for r in rs]
    return sum(xs) / len(xs) if xs else float("nan")


def row(rs):
    return [len(rs), mean(rs, "wd"), mean(rs, "pk"), mean(rs, "hemistich_f1_0") if False else sum(r["hemistich_f1_0"][2] for r in rs) / len(rs),
            sum(r["hemistich_f1_2"][2] for r in rs) / len(rs), sum(r["bayt_f1_0"][2] for r in rs) / len(rs), sum(r["exact"] for r in rs) / len(rs)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--final", action="store_true"); a = ap.parse_args()
    docs = [json.loads(l) for l in open(os.path.join(ROOT, "data/ds12/segmentation.jsonl"), encoding="utf-8")]
    split = {p["poem_id"]: p["split"] for p in lib.rj("data/ds01/export/poems.jsonl")}
    sets = ["train", "val"] + (["test"] if a.final else [])
    res = collections.defaultdict(list)
    for d in docs:
        sp = split[d["doc_id"]]
        if sp not in sets:
            continue
        r = score_doc(d)
        part = "train+val" if sp != "test" else "test"
        for key in (("all", part), (d["source_type"], part), (d["doc_id"][:3], part)):
            res[key].append(r)
    L = ["# Segmentation (O1) scored against DS12", "",
         "Segmenter: `src/emirati_poetry/segment.py` (line breaks, runs of three or more spaces, pairing or balanced cut for transcripts; no model). "
         "Gold: DS12 boundaries, which come from DS01's lines. Document-level means (each document counts once). **Headline: WindowDiff** (0 is perfect, window = half the mean gold segment); "
         "Pk beside it. Boundary F1 is for hemistich boundaries exact and within 2 characters, and for verse-line (bayt) boundaries exact; **exact match** = every hemistich boundary of the document right.",
         "The book documents carry the extractor's own layout (four spaces between hemistichs), so their scores show that the layout rule reads it back; "
         "the **transcripts** (typed by hand, layout varies) are where the rules are really tested. Rules were developed on train + val documents only"
         + ("; the test documents are scored below, once (the test split holds only 3 transcripts, so a perfect test score says little about the hand-typed layouts)." if a.final else "; test is not scored here (run with --final once)."), ""]
    cols = "| group | docs | WindowDiff | Pk | hemistich F1 | hemistich F1 (±2) | bayt F1 | exact match |\n|---|---|---|---|---|---|---|---|"
    for part in (["train+val"] + (["test"] if a.final else [])):
        L += [f"## {part}", "", cols]
        for key in sorted(k for k in res if k[1] == part):
            v = row(res[key]); L.append(f"| {key[0]} | {v[0]} | {v[1]:.4f} | {v[2]:.4f} | {v[3]:.3f} | {v[4]:.3f} | {v[5]:.3f} | {v[6]:.3f} |")
        L.append("")
    # per-document failures (ids only), for the rule log
    bad = [(d["doc_id"], round(score_doc(d)["wd"], 3)) for d in docs if split[d["doc_id"]] in sets and not score_doc(d)["exact"]]
    L += ["## Documents where a hemistich boundary is wrong", "", f"{len(bad)} of {sum(1 for d in docs if split[d['doc_id']] in sets)}: " + (", ".join(f"{i} ({w})" for i, w in bad[:40]) or "none")]
    print(report.write("segmentation.md" if a.final else "segmentation_dev.md", "\n".join(L)))


if __name__ == "__main__":
    main()
