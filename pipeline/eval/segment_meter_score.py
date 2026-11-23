"""
segment_meter_score.py - paragraph -> shaṭrs by the meter (src/emirati_poetry/segment_meter.py), scored on the 29 development poems (test not read).
Each poem is flattened to one run of reading words with no breaks; the segmenter sees only the words. Two reading sources: the owner's reading
(upper bound: the reading is right) and the out-of-fold ByT5 prediction (seed 1; what a pipeline would hand over). Baseline: a cut every K words,
K = the median hemistich length of the development pool. Writes results/segmentation_paragraph.md.
Usage: segment_meter_score.py [--poems N]
"""
import argparse, collections, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, fold_eval as FE, metrics, report
from emirati_poetry.segment_meter import Segmenter
from emirati_poetry.wazn import bahr_library as BL


VARIANTS = [("meter only", dict(rhyme=False, size=False)), ("meter + rhyme", dict(rhyme=True, size=False)), ("meter + rhyme + equal size", dict(rhyme=True, size=True))]


def poem_words(rows, readings):
    """-> (words, hemistich end offsets as cumulative word counts, bayt end offsets)"""
    words, ends, bayt_ends, last_bayt = [], [], [], None
    for r in rows:
        ws = lib.norm(readings.get(r["hid"], r["reading"])).split()
        words += ws; ends.append(len(words))
    return words, ends


def bayt_ends_of(rows, ends):
    out = []
    for k, r in enumerate(rows):
        if r["verse_structure"] != "shatrayn" or r["position"] != "sadr":
            out.append(ends[k]) if r["verse_structure"] != "shatrayn" else None
        else:
            pass
    # shatrayn: a bayt ends after its ajuz
    return [ends[k] for k, r in enumerate(rows) if r["verse_structure"] != "shatrayn" or r["position"] != "sadr"]


def score(gold_ends, pred_ends, n, tol=0):
    g, p = [e for e in gold_ends if e < n], [e for e in pred_ends if e < n]
    pr, rc, f = metrics.boundary_prf(g, p, tol=tol)
    return {"f1": f, "p": pr, "r": rc, "wd": metrics.window_diff(n, g, p)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--poems", type=int); a = ap.parse_args()
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    dev = [r for r in corpus.values() if r["split"] != "test" and r.get("gold_verdict") is not None]
    pids = sorted({r["poem_id"] for r in dev})[: a.poems]
    labels = {}
    import csv
    for row in csv.DictReader(open(os.path.join(lib.ROOT, "data/ds03/tables/poem_labels.csv"), encoding="utf-8")): labels[row["poem_id"]] = row["bahr"]
    pred = {h: c[0] for h, c in FE.load_runs("all", 1)["cands"].items()}
    lens = [len(lib.norm(r["reading"]).split()) for r in dev]; K = int(statistics.median(lens))
    seg = Segmenter()
    res = collections.defaultdict(list); bahr_ok = collections.defaultdict(list); rows_out = []
    t0 = time.time()
    for pid in pids:
        rows = sorted([r for r in dev if r["poem_id"] == pid], key=lambda r: (r["bayt_no"], r["position"] != "sadr"))
        for src, rd in (("owner reading", {}), ("ByT5 prediction", pred)):
            words, ends = poem_words(rows, rd); n = len(words)
            base = list(range(K, n, K)); gb = bayt_ends_of(rows, ends)
            for name, kw in VARIANTS:
                out = seg.run(words, **kw)
                pe = [j for _, j in out["spans"]]; pb = [j for _, j in out["bayts"]]
                res[(src, name)].append((pid, score(ends, pe, n), score(gb, pb, n), score(ends, pe, n, tol=1), len(rows)))
            pbs = base[1::2] if rows[0]["verse_structure"] == "shatrayn" else base
            res[(src, f"fixed cut every {K} words")].append((pid, score(ends, base, n), score(gb, pbs, n), score(ends, base, n, tol=1), len(rows)))
        print(pid, f"{time.time() - t0:.0f}s", flush=True)
    L = ["# Segmenting a paragraph into shaṭrs by the meter", "",
         f"Development poems only ({len(pids)} of 29; test not read). Each poem is turned into one run of reading words with no breaks and no gaps; the segmenter (`src/emirati_poetry/segment_meter.py`, no model, no LLM) sees only the words and the baḥr library. "
         "It scans every candidate run of words, takes the edit distance of its Khalīlī string to the nearest baḥr form as the cost of calling it one hemistich, and picks the cheapest cuts by dynamic programming; the variants add a second pass that charges a second hemistich for not ending on the poem's most common last letter (the rhyme) and for being far from the poem's median metrical length (equal weight of sadr and ʿajuz). "
         "A cut counts as right only if it is on the exact word. **Reading source:** the owner's reading is the upper bound (the reading is right). The ByT5 prediction is the out-of-fold seed-1 output, flattened; it is what a pipeline would hand over. "
         "In both, the words are the *reading's* words, not the printed ones: a real paragraph must be read first (ByT5 reads one hemistich at a time today, so reading a whole paragraph is the open step).", "",
         "| reading | method | hemistich boundary F1 | within ±1 word F1 | WindowDiff (lower is better) | bayt boundary F1 (WindowDiff) |", "|---|---|---|---|---|---|"]
    for (src, name), v in res.items():
        wts = [x[4] for x in v]
        mean = lambda sel, k: sum(sel(x)[k] * x[4] for x in v) / sum(wts)
        L.append(f"| {src} | {name} | {mean(lambda x: x[1], 'f1'):.3f} | {mean(lambda x: x[3], 'f1'):.3f} | {mean(lambda x: x[1], 'wd'):.3f} | {mean(lambda x: x[2], 'f1'):.3f} ({mean(lambda x: x[2], 'wd'):.3f}) |")
    L += ["", "Means are weighted by the number of hemistichs of each poem. No single baḥr is chosen: every run is compared with every form (owner, 10 Nov 2026). "
          "Not used here: the vocative and intro-phrase cues and the dialect-word density, which find where a poem starts inside prose; these poems are already poem-only.", "",
          "## Per poem (hemistich boundary F1, owner reading / ByT5 prediction, meter + rhyme + equal size)", "", "| poem | hemistichs | owner reading | ByT5 prediction |", "|---|---|---|---|"]
    byp = collections.defaultdict(dict)
    for (src, name), v in res.items():
        if name == "meter + rhyme + equal size":
            for pid, s, s2, s3, n in v: byp[pid][src] = (s["f1"], n)
    for pid in pids: L.append(f"| {pid} | {byp[pid]['owner reading'][1]} | {byp[pid]['owner reading'][0]:.2f} | {byp[pid]['ByT5 prediction'][0]:.2f} |")
    L += ["", "## Limits", "",
          "- The cost of a run depends on the library: a poem in a form the library lacks, or a heavily broken poem, is cut badly. A broken line is cut where its meter is closest to a form, which can move the cut to the wrong side of a word.",
          "- The meter alone does not know where one bayt ends and the next begins when both hemistichs have the same form; bayts are taken as every second hemistich, so one wrong cut shifts all later bayts. The rhyme at the end of every second hemistich is not yet used as a second cue.",
          "- Mashtour poems have no pairing; their bayt boundary equals the hemistich boundary.",
          "- Poem-level choice of the baḥr by majority is a design choice, not a ruling; the cuts are a proposal for the owner to confirm, never an edit."]
    print(report.write("segmentation_paragraph.md", "\n".join(L)))


if __name__ == "__main__":
    main()
