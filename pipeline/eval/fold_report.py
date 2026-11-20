#!/usr/bin/env python3
"""
fold_report.py - results/folds_byt5.md: the ByT5 + LoRA reading model on the 5 development folds x seeds, the baselines on the same folds, the
seeded learning curve, length buckets, cost and failure classes (EVALUATION_PROTOCOL §2-§5). Development pool only (29 poems, 632 lines): test is never read.
Every interval is a bootstrap over poems of the seed-mean per line and is labelled "sampling noise only"; the seed spread is the min-max over seeds.
Usage: python pipeline/eval/fold_report.py
"""
import collections, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, metrics, fold_eval as FE, report
from common import ROOT

SIZES = (100, 200, 300)


def seeds_complete(n):
    return [s for s in (1, 2, 3) if FE.complete(n, s)]


def fmt_seeds(vals, p=3):
    return f"{statistics.mean(vals):.{p}f} [{min(vals):.{p}f}–{max(vals):.{p}f}]" if vals else "n/a"


def ci(per_seed_recs, flt, key):
    """bootstrap over poems of the seed-mean per line; key in cer, med, verdict_acc, exact, state_exact"""
    hids = [h for h in per_seed_recs[0] if flt(h)]
    items = []
    for h in hids:
        rs = [ps[h] for ps in per_seed_recs if h in ps]
        avg = {k: statistics.mean(r[k] for r in rs if r.get(k) is not None) if any(r.get(k) is not None for r in rs) else None
               for k in ("dist", "len", "tdist", "tlen", "med", "tmed", "cmed", "v_ok", "exact", "state_exact", "rh_ok", "rl_ok", "fit", "q_ok", "mcost", "mn")}
        items.append((rs[0]["poem"], avg))
    nanmean = lambda xs: statistics.mean([x for x in xs if x is not None] or [float("nan")])
    fns = {"tcer": lambda xs: sum(x["tdist"] for x in xs) / max(1, sum(x["tlen"] for x in xs)),
           "cer": lambda xs: sum(x["dist"] for x in xs) / max(1, sum(x["len"] for x in xs)),
           "mark_err": lambda xs: sum(x["mcost"] for x in xs) / max(1, sum(x["mn"] for x in xs)),
           "med": lambda xs: nanmean([x["med"] for x in xs]),   # an empty reading has no Khalīlī string
           "tmed": lambda xs: nanmean([x["tmed"] for x in xs]), "cmed": lambda xs: nanmean([x["cmed"] for x in xs]),
           "rhyme_acc": lambda xs: nanmean([x["rh_ok"] for x in xs]), "rhyme_letters_acc": lambda xs: nanmean([x["rl_ok"] for x in xs]),
           "fit_rate": lambda xs: nanmean([x["fit"] for x in xs]), "qafiya_acc": lambda xs: nanmean([x["q_ok"] for x in xs]),
           "verdict_acc": lambda xs: statistics.mean(x["v_ok"] for x in xs), "exact": lambda xs: statistics.mean(x["exact"] for x in xs),
           "state_exact": lambda xs: statistics.mean(x["state_exact"] for x in xs if x["state_exact"] is not None)}
    return lib.bootstrap_by_poem(items, fns[key], boots=300)


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus); folds = F.load(corpus)
    dev = {h: r for h, r in corpus.items() if r["split"] != "test"}
    pdj = FE.poet_disjoint_lines(corpus, folds)
    sets = {"full": lambda h: True, "poet_disjoint": lambda h: h in pdj, "clean": lambda h: dev[h]["clean"]}
    L = [f"# {FE.MODEL[0]} + LoRA on the development folds (5 folds x 3 seeds)", "",
         "Development pool only: 29 train + val poems, 632 lines, 5 folds by poem (`data/ds03/tables/folds.csv`). Each line is predicted by a model that never saw its poem. "
         "Test is not read. Verdicts run the predicted reading through the rule-based scanner against the poem's gold class reference (whole-poem scope). "
         "Seed spread = min–max over seeds; intervals = bootstrap over poems of the seed-mean, **sampling noise only**. Early stopping used the held-out fold, so these CERs are slightly optimistic; "
         "the final model uses a fixed epoch count (median best epoch, below).", "",
         "## Folds and hygiene", "", F.summary(corpus, folds), "",
         f"Asserts passed: folds disjoint, no test poem in any fold, no development line with the text of a test line. Gold lines: {len(dev)}; broken (kasr or review) {sum(r['gold_verdict']['wazn'] != 'salim' for r in dev.values())}; "
         f"always answering سليم scores {1 - sum(r['gold_verdict']['wazn'] != 'salim' for r in dev.values()) / len(dev):.3f}.", ""]
    ss = seeds_complete("all")
    if not ss:
        L += ["No complete (5-fold) ByT5 run set yet."]
        print(report.write(f"folds_{FE.MODEL[0]}.md", "\n".join(L))); return
    per = {}
    for pf in (False, True):
        per[pf] = []
        for s in ss:
            run = FE.load_runs("all", s)
            ch = {h: (lib.postfilter_reading(c, corpus[h]["original"])[0] if pf else c[0]) for h, c in run["cands"].items()}
            per[pf].append(FE.perline(corpus, ch))
    for pf in (False, True):
        L += [f"## Main configuration (r16, early stopping), {'with' if pf else 'without'} the Expert Rules post-filter; seeds {ss}", "",
              "Mark error and tolerant letter error follow the penalty scheme learnt from the owner's readings (`results/reading_patterns.md`, rulings 8, 10–12): spaces ignored; a spelling that keeps the Khalīlī string is free, a change that adds, removes or moves a symbol costs 1; which vowel mark is free, a missed sukun costs 1, an extra sukun 0.5. "
              "Tolerant metrical distance (the smaller of the distance to the gold string and to the poem's class reference) and rhyme sound (the line end with its short and long vowels) are defined in `results/metrics_guide.md` (12 Nov 2026).", "",
              "| set | n | mark error (seeds) | sukun recall (seeds) | letter error, tolerant (seeds) [interval] | CER as scored: spaces and marks (seeds) [interval] | metrical edit distance (seeds) [interval] | tolerant metrical distance (seeds) [interval] | exact (seeds) | verdict acc (seeds) [interval] | MCC (seeds) | balanced acc | collapse guard passed | line-exact letter states | rhyme sound (seeds) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for sname, flt in sets.items():
            sm = [FE.summarise([r for h, r in ps.items() if flt(h)]) for ps in per[pf]]
            L.append(f"| {sname} | {sm[0]['n']} | {fmt_seeds([m['mark_err'] for m in sm])} | {fmt_seeds([m['sukun_recall'] for m in sm])} | {fmt_seeds([m['tcer'] for m in sm])} {report.cell(ci(per[pf], flt, 'tcer'))[5:]} | {fmt_seeds([m['cer'] for m in sm])} {report.cell(ci(per[pf], flt, 'cer'))[5:]} | {fmt_seeds([m['med'] for m in sm])} {report.cell(ci(per[pf], flt, 'med'))[5:]} | "
                     f"{fmt_seeds([m['tmed'] for m in sm])} {report.cell(ci(per[pf], flt, 'tmed'))[5:]} | "
                     f"{fmt_seeds([m['exact'] for m in sm])} | {fmt_seeds([m['verdict_acc'] for m in sm])} {report.cell(ci(per[pf], flt, 'verdict_acc'))[5:]} | {fmt_seeds([m['mcc'] for m in sm], 2)} | "
                     f"{fmt_seeds([m['bal_acc'] for m in sm], 2)} | {sum(m['collapse_ok'] for m in sm)} of {len(sm)} | {fmt_seeds([m['state_exact'] for m in sm])} | {fmt_seeds([m['rhyme_acc'] for m in sm])} |")
        L += ["", f"Reference: always answering سليم scores {sm[0]['always_sound_acc']:.3f} verdict accuracy and MCC 0 on the full set; {sm[0]['n_broken']} broken lines among {sm[0]['n']}. "
              "A model passes the collapse guard only if at least half of the broken and half of the sound lines are right.", ""]
    # baselines on the same folds
    cl = json.load(open(os.path.join(FE.DIR, "classic_oof.json"), encoding="utf-8")) if os.path.exists(os.path.join(FE.DIR, "classic_oof.json")) else None
    if cl:
        lex = FE.perline(corpus, {h: v["reading"] for h, v in cl["lexicon"].items()})
        sm = FE.summarise(list(lex.values()))
        crf_exact = [metrics.line_exact(corpus[h]["states"], v["states"]) for h, v in cl["crf"].items() if corpus[h]["states"]]
        L += ["## Baselines on the same folds (deterministic given a fold, so no seed spread)", "",
              "| model | CER | metrical edit distance | verdict acc | MCC | balanced acc | line-exact letter states |", "|---|---|---|---|---|---|---|",
              f"| always سليم | n/a | n/a | {sm['always_sound_acc']:.3f} | 0.00 | 0.50 | n/a |",
              f"| lexicon lookup | {sm['cer']:.3f} | {sm['med']:.3f} | {sm['verdict_acc']:.3f} | {sm['mcc']:.2f} | {sm['bal_acc']:.2f} | n/a |",
              f"| feature CRF (letter states) | n/a | n/a | n/a | n/a | n/a | {sum(crf_exact) / len(crf_exact):.3f} |", ""]
    # letter-state task: per-letter metrics (the line-exact figure is the harshest view of the same predictions)
    hs = [h for h in cl["crf"] if corpus[h]["states"] and len(corpus[h]["states"]) == len(cl["crf"][h]["states"])]
    gold = [x for h in hs for x in corpus[h]["states"]]; pred = [x for h in hs for x in cl["crf"][h]["states"]]
    f1 = {}
    for k in ("moving", "sakin", "silent"):
        tp = sum(g == k and p == k for g, p in zip(gold, pred)); fp = sum(g != k and p == k for g, p in zip(gold, pred)); fn = sum(g == k and p != k for g, p in zip(gold, pred))
        pr, rc = tp / max(1, tp + fp), tp / max(1, tp + fn); f1[k] = 2 * pr * rc / max(1e-9, pr + rc)
    wrong = [sum(g != p for g, p in zip(corpus[h]["states"], cl["crf"][h]["states"])) for h in hs]
    L += ["### Letter-state task (CRF): the same predictions, three ways", "",
          "| view | value |", "|---|---|",
          f"| per-letter accuracy ({len(gold)} printed letters) | {sum(g == p for g, p in zip(gold, pred)) / len(gold):.3f} |",
          f"| macro F1 over moving / still / silent (a fourth state, doubled, has 3 letters and is left out) | {sum(f1.values()) / 3:.3f} (moving {f1['moving']:.2f}, still {f1['sakin']:.2f}, silent {f1['silent']:.2f}) |",
          f"| lines with at most 1 / 2 / 3 wrong letters | {sum(w <= 1 for w in wrong) / len(hs):.3f} / {sum(w <= 2 for w in wrong) / len(hs):.3f} / {sum(w <= 3 for w in wrong) / len(hs):.3f} |",
          f"| lines with every letter right (the harsh view above) | {sum(w == 0 for w in wrong) / len(hs):.3f} |", "",
          "A line of about 30 letters has 30 chances to be wrong, so line-exact is low even when 9 letters in 10 are right. The headline for this task is the per-letter accuracy with the macro F1, "
          "against the baseline of always giving a letter its most frequent state (learnt on the other folds; 0.766).", ""]
    # learning curve
    L += ["## Seeded learning curve (nested training subsets per seed, same 5 folds, no post-filter)", "",
          "| training lines per fold (of about 506) | seeds | CER | metrical edit distance | verdict acc | MCC |", "|---|---|---|---|---|---|"]
    for n in SIZES + ("all",):
        sn = seeds_complete(n)
        if not sn:
            continue
        sm = [FE.summarise(list(FE.perline(corpus, {h: c[0] for h, c in FE.load_runs(n, s)["cands"].items()}).values())) for s in sn]
        L.append(f"| {n} | {len(sn)} | {fmt_seeds([m['cer'] for m in sm])} | {fmt_seeds([m['med'] for m in sm])} | {fmt_seeds([m['verdict_acc'] for m in sm])} | {fmt_seeds([m['mcc'] for m in sm], 2)} |")
    L.append("")
    # length buckets
    recs = per[False][0]
    qs = statistics.quantiles([r["glen"] for r in recs.values()], n=3)
    buckets = [("short", lambda r: r["glen"] <= qs[0]), ("middle", lambda r: qs[0] < r["glen"] <= qs[1]), ("long", lambda r: r["glen"] > qs[1])]
    L += ["## By line length (gold reading length terciles; seed " + str(ss[0]) + ")", "", "| bucket | lines | CER | metrical edit distance | verdict acc |", "|---|---|---|---|---|"]
    for name, b in buckets:
        sm = FE.summarise([r for r in recs.values() if b(r)])
        L.append(f"| {name} (≤{qs[0]:.0f} / ≤{qs[1]:.0f} / longer letters) | {sm['n']} | {sm['cer']:.3f} | {sm['med']:.3f} | {sm['verdict_acc']:.3f} |")
    # cost and failures
    metas = [m for s in ss for m in FE.load_runs("all", s)["meta"]]
    be = [m["best_epoch"] for m in metas if m["best_epoch"]]
    L += ["", "## Cost and early stopping", "",
          f"- Best epoch over the {len(be)} runs: median {statistics.median(be):.0f}, range {min(be)}–{max(be)} (patience 3, maximum 30). "
          + (f"**The final model will be trained for {statistics.median(be):.0f} epochs, fixed.**" if FE.MODEL[0] == "byt5" else f"A fixed-epoch run of this model would use {statistics.median(be):.0f} epochs; the final model is ByT5 (`results/folds_byt5.md`)."),
          f"- Training time per run: mean {statistics.mean(m['seconds'] for m in metas):.0f} s on the Apple M4 Max (MPS). Beam-4 decoding: "
          + (f"{statistics.mean(m['seconds_per_hemistich_beam4'] for m in metas if m['seconds_per_hemistich_beam4']):.2f} s per hemistich." if any(m['seconds_per_hemistich_beam4'] for m in metas) else "not recorded for these runs."), "",
          "## Failure classes (no post-filter, summed over seeds)", ""]
    tot = collections.Counter()
    for ps in per[False]:
        for r in ps.values():
            tot["lines"] += 1; tot["leak"] += r["leak"]; tot["degenerate"] += r["degenerate"]; tot["flagged"] += int(r["flags"] > 0)
    L += [f"- verse leak (output letters are not an alignment of the printed letters): {tot['leak']} of {tot['lines']}",
          f"- degenerate (much longer than the gold reading, or repeated): {tot['degenerate']} of {tot['lines']}",
          f"- readings carrying an R1/R2/F1 flag (what the post-filter removes): {tot['flagged']} of {tot['lines']}"]
    print(report.write(f"folds_{FE.MODEL[0]}.md", "\n".join(L)))


if __name__ == "__main__":
    main()
