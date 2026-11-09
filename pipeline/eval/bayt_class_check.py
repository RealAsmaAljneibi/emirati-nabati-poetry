#!/usr/bin/env python3
"""
bayt_class_check.py - does a bayt-level class (sadr + ajuz as one repeating unit) rescue lines the per-position classes call broken?
Per poem: the pair (sadr string, ajuz string) of each bayt, on the folded Khalili strings the engine compares. A broken line (wazn not salim) is
"rescued" when its bayt's pair recurs in at least one other bayt of the poem. Read-only; writes results/bayt_class_check.md (ids only).
"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, report

def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    sc = {r["hemistich_id"]: r for r in lib.rj("data/ds03/tables/scans.jsonl")}
    by = collections.defaultdict(lambda: collections.defaultdict(dict))
    for h, r in corpus.items():
        if h in sc and sc[h]["khalili_metrical"] and r["gold_verdict"]:
            by[r["poem_id"]][r["bayt_no"]][r["position"]] = (h, sc[h]["khalili_metrical"], r["gold_verdict"]["wazn"])
    tot = collections.Counter(); rows = []
    for pid, bs in sorted(by.items()):
        pairs = {b: (v["sadr"][1], v["ajuz"][1]) for b, v in bs.items() if "sadr" in v and "ajuz" in v}
        cnt = collections.Counter(pairs.values())
        brk = [(b, v) for b, v in bs.items() for pos in v if v[pos][2] != "salim" for v in [bs[b]]]
        broken_b = sorted({b for b, v in bs.items() if any(x[2] != "salim" for x in v.values())})
        resc = [b for b in broken_b if b in pairs and cnt[pairs[b]] >= 2]
        clean_b = [b for b, v in bs.items() if all(x[2] == "salim" for x in v.values())]
        nbl = sum(x[2] != "salim" for v in bs.values() for x in v.values())
        top = cnt.most_common(1)[0][1] if cnt else 0
        tot["bayts"] += len(bs); tot["broken_bayts"] += len(broken_b); tot["rescued_bayts"] += len(resc); tot["broken_lines"] += nbl
        rows.append((pid, len(bs), len(broken_b), len(resc), top, len(cnt), resc))
    cl = [r for r in rows if r[3]]
    L = ["# Bayt-level class check", "",
         "Question: if a bayt (ṣadr + ʿajuz together) may be the repeating unit, how many bayts that the per-position classes call broken would be consistent? "
         "Test: a broken bayt is *rescued* when its (ṣadr string, ʿajuz string) pair occurs in at least one other bayt of the same poem (folded Khalīlī strings, as compared by the engine). "
         "Read-only. Whether a rescued pair is also a listed baḥr template is **not** checked (that needs the template library and Bu Nasser).", "",
         f"All poems: {tot['bayts']} bayts, {tot['broken_bayts']} broken under per-position classes ({tot['broken_lines']} broken lines), **{tot['rescued_bayts']} of those bayts have a pair that recurs**.", "",
         "A recurring pair is weak evidence by itself: two bayts can share a wrong pair. It marks candidates for Bu Nasser, not corrections.", "",
         "| poem | bayts | broken bayts | broken with a recurring pair | largest pair group | distinct pairs |", "|---|---|---|---|---|---|"]
    L += [f"| {p} | {n} | {b} | {r} | {t} | {d} |" for p, n, b, r, t, d, _ in rows if b]
    L += ["", "Rescued bayt numbers per poem:", ""] + [f"- {p}: {', '.join(map(str, rs))}" for p, *_, rs in rows if rs]
    print(report.write("bayt_class_check.md", "\n".join(L)))
main()
