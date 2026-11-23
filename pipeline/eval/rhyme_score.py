#!/usr/bin/env python3
"""
rhyme_score.py - O4 rhyme (qafiya) breach detection, plan item 1. Rule-based engine, no training, so it is scored on all 58 poems.
Design (EVALUATION_PROTOCOL §4.1): the rhyme verdict comes from the engine's rhyme check on the owner's readings.
  negatives: every real line of every madmouma poem, scanned as the owner left it (legitimate variants included: they are the
             false-alarm test).
  positives: copies of a poem in which ONE line has its last word replaced by the last word of a line of another poem
             (a known breach). Type "rawi": the donor word has another rawi; type "radf": same rawi, other radf (harder).
             Seeds 1-3, up to 2 lines per poem per seed and type; the copy is scanned as a whole poem.
Score of a line = ordinal severity of the engine's rhyme reason (0 ok, 1 tasis differs, 2 radf differs, 3 rawi differs).
Baseline = the printed last letter differs from the class's most common printed last letter (what a spelling-only checker sees).
Headline: average precision and the false-alarm rate on legitimate lines at recall 0.9, bootstrap over poems ("sampling noise only").
No verse is written anywhere: donor words are used in memory only. Output: results/rhyme_breach.md
Usage: python pipeline/eval/rhyme_score.py
"""
import collections, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, metrics, report
from emirati_poetry.wazn import engine

SEV = {"tasis_differs": 1, "radf_differs": 2, "rawi_differs": 3}
SEEDS = (1, 2, 3)


def severity(L):
    reason = (L["verdict"].get("qafiya_reason") or "").split(";")[0].strip()
    return SEV.get(reason, 0)


def scan(corpus, pid, anchors, readings=None, originals=None):
    rs, lines = lib.poem_lines(corpus, pid, readings, originals)
    res = engine.scan_poem(pid, lines, rs[0]["verse_structure"], anchors.get(pid))
    return rs, res


def last_word(text):
    w = text.split()
    return w[-1] if w else ""


def last_letter(text):
    ls = [c for c in text if lib.is_letter(c) and c != "ـ"]
    return metrics_norm(ls[-1]) if ls else ""


def metrics_norm(c):
    return {"ى": "ي", "أ": "ا", "إ": "ا", "آ": "ا", "ض": "ظ", "ة": "ه"}.get(c, c)


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    anchors = lib._anchors()
    analysis = {p["poem_id"]: p for p in lib.rj("data/ds03/tables/poem_analysis.jsonl")}
    pids = sorted(p for p in analysis if analysis[p]["rhyme_structure"] == "madmouma")
    skipped = sorted(p for p in analysis if analysis[p]["rhyme_structure"] != "madmouma")
    base, info = {}, {}
    for pid in pids:
        rs, res = scan(corpus, pid, anchors)
        base[pid] = (rs, res)
        by_cls = collections.defaultdict(list)
        for r, L in zip(rs, [{x["hemistich_id"]: x for x in res["lines"]}[r["hid"]] for r in rs]):
            by_cls[L["class"]].append((r, L))
        info[pid] = by_cls
    # pools of donor words by class: (poem, rawi, radf, printed last word, reading last word)
    donors = collections.defaultdict(list)
    ref_rawi = {}
    for pid, by_cls in info.items():
        for cls, items in by_cls.items():
            c = collections.Counter(L["rhyme"]["rawi"] for _, L in items if L["rhyme"])
            c2 = collections.Counter((L["rhyme"]["rawi"], L["rhyme"]["radf"]) for _, L in items if L["rhyme"])
            ref_rawi[(pid, cls)] = (c.most_common(1)[0][0], c2.most_common(1)[0][0][1]) if c else (None, None)
            for r, L in items:
                if L["rhyme"] and L["rhyme"]["rawi"]:
                    donors[cls].append((pid, L["rhyme"]["rawi"], L["rhyme"]["radf"], last_word(r["original"]), last_word(r["reading"])))
    neg, pos, base_neg, base_pos = [], [], [], []
    for pid, by_cls in info.items():
        rs, res = base[pid]
        for cls, items in by_cls.items():
            letters = collections.Counter(last_letter(r["original"]) for r, _ in items)
            mode = letters.most_common(1)[0][0]
            for r, L in items:
                meta = {"hid": r["hid"], "clean": r["clean"], "pid": pid}
                neg.append((pid, (severity(L), meta))); base_neg.append((pid, (int(last_letter(r["original"]) != mode), meta)))
    n_by_type = collections.Counter()
    for pid, by_cls in info.items():
        for typ in ("rawi", "radf"):
            for seed in SEEDS:
                rng = random.Random(f"{pid}-{typ}-{seed}")
                cand = [(cls, r, L) for cls, items in by_cls.items() for r, L in items if L["rhyme"] and L["rhyme"]["rawi"]]
                rng.shuffle(cand)
                for cls, r, L in cand[:2]:
                    rr, rd = ref_rawi[(pid, cls)]
                    if typ == "rawi":
                        pool = [d for d in donors[cls] if d[0] != pid and d[1] != rr]
                    else:
                        pool = [d for d in donors[cls] if d[0] != pid and d[1] == rr and d[2] != rd]
                    if not pool:
                        continue
                    d = rng.choice(pool)
                    rw = r["reading"].split(); rw[-1] = d[4]
                    ow = r["original"].split(); ow[-1] = d[3]
                    rs2, res2 = scan(corpus, pid, anchors, {r["hid"]: " ".join(rw)}, {r["hid"]: " ".join(ow)})
                    m = {x["hemistich_id"]: x for x in res2["lines"]}
                    L2 = m[r["hid"]]
                    meta = {"hid": r["hid"], "clean": r["clean"], "pid": pid, "type": typ}
                    pos.append((pid, (severity(L2), meta)))
                    letters = collections.Counter(last_letter(x["original"]) for x, _ in by_cls[cls])
                    base_pos.append((pid, (int(metrics_norm(last_letter(" ".join(ow))) != letters.most_common(1)[0][0]), meta)))
                    n_by_type[typ] += 1

    def evaluate(neg_items, pos_items, flt):
        N = [(p, x) for p, x in neg_items if flt(x[1])]; P = [(p, x) for p, x in pos_items if flt(x[1])]
        allitems = [(p, (0, s)) for p, (s, _) in N] + [(p, (1, s)) for p, (s, _) in P]
        ap = lib.bootstrap_by_poem(allitems, lambda xs: metrics.average_precision([a for a, _ in xs], [b for _, b in xs]), boots=500)
        far = lib.bootstrap_by_poem(allitems, lambda xs: metrics.operating_point([a for a, _ in xs], [b for _, b in xs], 0.9)[0], boots=500)
        flagged = sum(1 for _, (s, _) in P if s > 0) / max(1, len(P))
        fa_any = sum(1 for _, (s, _) in N if s > 0) / max(1, len(N))
        return {"n_neg": len(N), "n_pos": len(P), "prevalence": len(P) / max(1, len(P) + len(N)), "AP": ap, "FAR@R0.9": far, "recall(any flag)": flagged, "false alarm(any flag)": fa_any}

    sets = {"full": lambda m: True, "clean": lambda m: m["clean"], "full minus weak poems": lambda m: m["pid"] not in lib.WEAK}
    L = ["# Rhyme (qāfiya) breach detection (O4)", "",
         "Rule-based, nothing trained, so every line of the 56 poems whose rhyme structure the engine classes as madmouma is scored; the 2 unclassified poems are skipped "
         f"({', '.join(skipped)}). **Negatives** = the real lines as the owner left them (legitimate variants included). **Positives** = copies of a poem with one line's last "
         "word swapped for the last word of a line of another poem (known breach); type rawi = other rawī, type radf = same rawī, other radf. Seeds 1-3, up to two lines per poem, seed and type; the donor words are used in memory only.",
         "The prevalence of breaches below is set by this design, so AP is only comparable inside this table; the false-alarm rate at recall 0.9 is independent of it. "
         "Intervals: bootstrap over poems, 500 draws, **sampling noise only**. The score is the ordinal severity of the engine's rhyme reason (0 ok … 3 rawī differs).", ""]
    for title, N, P in (("Engine rhyme check (phonetic, from the owner's readings)", neg, pos), ("Baseline: printed last letter differs from the class's usual (spelling only)", base_neg, base_pos)):
        L += [f"## {title}", "", "| set | legit lines | breaches | prevalence | AP | false-alarm rate at recall 0.9 | recall (any flag) | false alarms (any flag) |", "|---|---|---|---|---|---|---|---|"]
        for sname, flt in sets.items():
            e = evaluate(N, P, flt)
            L.append(f"| {sname} | {e['n_neg']} | {e['n_pos']} | {e['prevalence']:.3f} | {report.cell(e['AP'])} | {report.cell(e['FAR@R0.9'])} | {e['recall(any flag)']:.3f} | {e['false alarm(any flag)']:.3f} |")
        L.append("")
        for typ in ("rawi", "radf"):
            Pt = [(p, x) for p, x in P if x[1]["type"] == typ]
            e = evaluate(N, Pt, sets["full"])
            L.append(f"- type {typ}: {e['n_pos']} breaches, AP {report.cell(e['AP'])}, false-alarm rate at recall 0.9 {report.cell(e['FAR@R0.9'])}")
        L.append("")
    sev = collections.Counter(s for _, (s, _) in neg)
    L += ["## Where the engine's false alarms on legitimate lines sit", "", "| severity | lines |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(sev.items())]
    L += ["", "## Limits of this test", "",
          "- Breaches are synthetic and single (one swapped last word in a poem of about two dozen lines), and the donor words come from the same corpus. "
          "A poem with many deviant endings would shift the class reference itself; the engine would then flag the minority, which is a design property, not a finding.",
          "- A radf difference counts as a breach here because the engine reports it as a reason; whether Bu Nasser rules it a breach in Nabati is not settled "
          "(`TODO(expert)`). The rawī type is the clear one.",
          "- Repeated rhyme words (دوس) and rhyme strain (عسف) are not tested: the first is evidence for a human only, the second is not machine-detectable in Phase 1.",
          "- The 2 poems with an unclassified rhyme structure and all mashtour/taghrouda poems (none in the gold) are outside this test."]
    print(report.write("rhyme_breach.md", "\n".join(L)))


if __name__ == "__main__":
    main()
