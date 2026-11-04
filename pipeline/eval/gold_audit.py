#!/usr/bin/env python3
"""
gold_audit.py - T1: define, audit and freeze the "untouched" subset of the DS03 gold.
Rule: a reading is in the subset when its marks_source tag (the LAST change to the line) is one of hand, owner-corrected,
llm-fewshot:*, owner-rules-*, reviewer-accepted-* ; i.e. no baḥr template was in view at the last change. Everything else
(engine-proposed corrections and the owner's anchor-sheet edits) is excluded.
Writes docs/plans/gold_audit_2026-11-05.md (no verse, ids only), data/splits/clean_eval_subset.txt, data/reports/gold_audit_lines.csv.
Read-only on the workbook.
"""
import collections, csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, GOLD, CLEAN, load_gold, is_clean, sha

# time the round was applied = timestamp of the backup taken just before the NEXT write (data/backup/prosodic_before_*)
ROUND_TIME = {
    "owner-rules-2026-11-04": "2026-11-04 13:02:44 (backup before merge)",
    "reviewer-accepted-2026-11-04": "2026-11-04 13:02:44 (backup before merge)",
    "owner-learned-rule-2026-11-04": "2026-11-04 13:15:51 (backup before learned)",
    "metre-guided-2026-11-04": "2026-11-04 13:40:57 (backup before metre)",
    "owner-learned2-2026-11-04": "2026-11-04 15:08:52 (backup before learned2)",
    "owner-article-lam-2026-11-04": "2026-11-04 15:07:20 (backup before lam)",
    "owner-learned3-2026-11-04": "2026-11-04 15:24:32 (backup before learn3)",
    "owner-learned4-2026-11-04": "2026-11-04 17:50:15 (backup before learn4)",
    "owner-balance-2026-11-04": "2026-11-04 18:15:55 (backup before balance)",
}
FINAL_RESCAN = "2026-11-04 20:11:16 (data/reports/rescan_2026-11-04)"


def when(tag):
    if tag in ROUND_TIME:
        return ROUND_TIME[tag]
    if tag.startswith("owner-anchor-2026-11-04"):
        return "2026-11-04, anchors sheet round " + (tag[-1] if tag[-1].isalpha() else "a") + " (backups prosodic_before_*)"
    return "before 2026-11-04"


def main():
    rows = load_gold()
    keep = [r for r in rows if is_clean(r["marks_source"])]
    drop = [r for r in rows if not is_clean(r["marks_source"])]
    with open(CLEAN, "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(r["hemistich_id"] for r in keep)) + "\n")
    os.makedirs(os.path.join(ROOT, "data/reports"), exist_ok=True)
    with open(os.path.join(ROOT, "data/reports/gold_audit_lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["hemistich_id", "poem_id", "split", "marks_source", "in_clean_subset", "last_change"])
        for r in rows:
            w.writerow([r["hemistich_id"], r["poem_id"], r["split"], r["marks_source"], int(is_clean(r["marks_source"])), when(str(r["marks_source"]))])
    by_split = collections.Counter(r["split"] for r in rows); kb = collections.Counter(r["split"] for r in keep)
    tag_k = collections.Counter(str(r["marks_source"]) for r in keep); tag_d = collections.Counter(str(r["marks_source"]) for r in drop)
    per_poem = collections.defaultdict(lambda: [0, 0, ""]); 
    for r in rows:
        p = per_poem[r["poem_id"]]; p[0] += 1; p[1] += is_clean(r["marks_source"]); p[2] = r["split"]
    L = ["# Gold audit, 5 Nov 2026", "",
         "Read-only audit of the 1,328 confirmed readings in `prosodic_emirati_pronunciation.xlsx`. No reading, no `original_text` and no gold file was changed.", "",
         "## The rule", "",
         "A line belongs to the **clean subset** when its `marks_source` tag, which records only the **last** change to the line, is one of: `hand`, `owner-corrected`, `llm-fewshot:*`, `owner-rules-*`, `reviewer-accepted-*`. "
         "In all of these no baḥr template was in view when the reading was last changed. Everything else was adjusted or edited with a template visible (engine-proposed corrections, and the owner's own edits on the anchors sheet).", "",
         f"Subset size: **{len(keep)} of {len(rows)}** lines. Frozen in `data/splits/clean_eval_subset.txt` (one hemistich_id per line, sorted); sha256 of that file: `{sha(CLEAN)}`.", "",
         "## Counts by split", "", "| split | gold lines | clean | excluded |", "|---|---|---|---|"]
    for s in ("train", "val", "test"):
        L.append(f"| {s} | {by_split[s]} | {kb[s]} | {by_split[s]-kb[s]} |")
    L += ["", "## The \"91 excluded lines\" in the task brief does not match the data", "",
          f"The brief expects 91 excluded lines. The data gives **{len(drop)} excluded** of {len(rows)}. 91 equals 632 (train + val) minus 541, "
          f"but the 541 is counted over all 1,328 lines, and train+val holds {kb['train']+kb['val']} clean lines (so {632-kb['train']-kb['val']} excluded there). "
          "Nothing was forced to match. The full per-line list (id, split, tag, last change) is in `data/reports/gold_audit_lines.csv` (git-ignored).", "",
          "## Tags kept", "", "| tag | lines |", "|---|---|"]
    L += [f"| `{t}` | {n} |" for t, n in sorted(tag_k.items())]
    L += ["", "## Tags excluded, with the reason and the time of the last change", "",
          "The tag stores no timestamp of its own. The time is that of the round that wrote it, taken from the backup the round made just before it wrote "
          f"(`data/backup/prosodic_before_*`). The final scanner run is {FINAL_RESCAN}; every excluded tag was written before it, "
          "so a scanner result existed before each of these changes.", "",
          "| tag | lines | last change (round) | reason excluded |", "|---|---|---|---|"]
    for t, n in sorted(tag_d.items()):
        reason = "engine-proposed, template as hint" if not t.startswith("owner-anchor") else "owner edit with the template visible on the anchors sheet"
        L.append(f"| `{t}` | {n} | {when(t)} | {reason} |")
    L += ["", "## Per-poem counts", "", "| poem | split | lines | clean | excluded |", "|---|---|---|---|---|"]
    for pid, (n, c, s) in sorted(per_poem.items(), key=lambda x: (x[1][2], x[0])):
        L.append(f"| {pid} | {s} | {n} | {c} | {n-c} |")
    L += ["", "## Caveats", "",
          "- A clean tag does not prove the owner never saw a scan: review workbooks with fit columns existed from 3 Nov, so `owner-corrected` lines may still be scanner-influenced. The subset is *template-untouched*, not scanner-blind.",
          "- Test gold was produced by correcting model drafts (datasheet, 31 Oct note); the subset does not remove that anchoring.",
          "- The tag records the last change only; a line first adjusted and later hand-corrected would show as clean.",
          f"- Poems with no clean line: " + (", ".join(p for p, v in sorted(per_poem.items()) if v[1] == 0) or "none") + "."]
    open(os.path.join(ROOT, "docs/plans/gold_audit_2026-11-05.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(len(keep), len(drop), dict(kb))


if __name__ == "__main__":
    main()
