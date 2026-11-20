"""
llm_report.py - results/llm_rows.md: the hosted LLM rows (llm_baseline.py, zero-shot and few-shot) scored with the same per-line metrics as the fold
reports (fold_eval.perline: mark error, sukun recall, tolerant letter error, CER as scored, metrical edit distance, verdict accuracy), beside the
learned models' out-of-fold predictions on the SAME 100 validation lines, so the columns are comparable. Rule-based scanner only; nothing is sent
to any service here; the saved answers in data/reports/preds/llm_raw_<mode>_<model>.json are read as they are (an empty answer is scored as empty).
Intervals: bootstrap over poems, sampling noise only. Usage: python pipeline/eval/llm_report.py
"""
import glob, json, os, random, re, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, fold_eval as FE, report
from fold_report import ci, fmt_seeds as _fmt_seeds
from reading_models import PREDS

HEAD = ("| row | n | empty answers | mark error | sukun recall | letter error, tolerant [interval] | CER as scored: spaces and marks [interval] | "
        "metrical edit distance [interval] | tolerant metrical distance [interval] | exact | verdict acc [interval] | MCC | rhyme sound |")
SEP = "|---|---|---|---|---|---|---|---|---|---|---|---|---|"


def sample_hids(corpus, n=100):
    """the lines llm_baseline.py sends: the same seeded draw from the validation split"""
    val = random.Random(5).sample([r for r in corpus.values() if r["split"] == "val"], n)
    return [r["hid"] for r in val]


def row(label, per_seed, hids, empty=""):
    """per_seed: list (one per seed) of {hid: perline record}; restricted to hids"""
    flt = lambda h: h in hids
    sm = [FE.summarise([r for h, r in ps.items() if flt(h)]) for ps in per_seed]
    if not sm or not sm[0]:
        return f"| {label} | 0 | {empty} | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |"
    c = lambda k: report.cell(ci(per_seed, flt, k))[5:]
    fmt_seeds = _fmt_seeds if len(sm) > 1 else (lambda vals, p=3: f"{vals[0]:.{p}f}")     # one seed or one hosted run: no min–max
    return (f"| {label} | {sm[0]['n']} | {empty} | {fmt_seeds([m['mark_err'] for m in sm])} | {fmt_seeds([m['sukun_recall'] for m in sm])} | "
            f"{fmt_seeds([m['tcer'] for m in sm])} {c('tcer')} | {fmt_seeds([m['cer'] for m in sm])} {c('cer')} | {fmt_seeds([m['med'] for m in sm])} {c('med')} | "
            f"{fmt_seeds([m['tmed'] for m in sm])} {c('tmed')} | "
            f"{fmt_seeds([m['exact'] for m in sm])} | {fmt_seeds([m['verdict_acc'] for m in sm])} {c('verdict_acc')} | {fmt_seeds([m['mcc'] for m in sm], 2)} | {fmt_seeds([m['rhyme_acc'] for m in sm])} |")


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    hids = set(sample_hids(corpus))
    sub = {h: corpus[h] for h in hids}
    L = ["# Hosted LLM rows beside the learned models, on the same 100 validation lines", "",
         "The 100 lines are the seeded sample `llm_baseline.py` sends (validation split, development pool; test is never sent). Zero-shot: the printed hemistich "
         "and the task statement; few-shot: five training examples chosen by character 3-gram overlap. No owner lexicon is given to any hosted model. "
         "The learned models' rows are their out-of-fold predictions for the same lines (each line predicted by a model that never saw its poem), "
         "seed mean with min–max in brackets. Metrics as in `results/folds_byt5.md`: the penalty scheme of `results/reading_patterns.md` for letters and marks, "
         "CER as scored on the raw string, metrical edit distance on the Khalīlī string, verdict accuracy by the whole-poem scan. Intervals: bootstrap over poems, "
         "**sampling noise only**. An empty hosted answer (refusal or cut-off) is scored as an empty reading and counted in the column. "
         "Tolerant metrical distance and rhyme sound (12 Nov 2026) are explained in `results/metrics_guide.md`.", "",
         f"Lines with a gold verdict: {sum(1 for r in sub.values() if r['gold_verdict'] is not None)} of {len(sub)}; broken (kasr or review): "
         f"{sum(1 for r in sub.values() if r['gold_verdict'] and r['gold_verdict']['wazn'] != 'salim')}; always answering سليم scores "
         f"{1 - sum(1 for r in sub.values() if r['gold_verdict'] and r['gold_verdict']['wazn'] != 'salim') / max(1, sum(1 for r in sub.values() if r['gold_verdict'] is not None)):.3f}.", "",
         "## Hosted models", "", HEAD, SEP]
    files = sorted(glob.glob(os.path.join(PREDS, "llm_raw_*.json")))
    for p in files:
        m = re.match(r"llm_raw_(zero|few)_(.+)\.json", os.path.basename(p))
        if not m:
            continue
        mode, model = m.groups()
        raw = json.load(open(p, encoding="utf-8"))
        preds = {h: (v[0] if isinstance(v, list) else v) for h, v in raw.items() if h in hids}
        if not preds:
            continue
        empty = sum(1 for v in preds.values() if not v)
        sp = p.replace("llm_raw_", "llm_stop_")
        stops = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
        ref = sum(1 for h, v in preds.items() if not v and stops.get(h) == "refusal"); cut = sum(1 for h, v in preds.items() if not v and stops.get(h) in ("max_tokens", "length"))
        note = f"{empty}" + (f" ({ref} refused, {cut} cut off)" if stops and empty else "")
        label = f"{model} {mode}-shot" + (f" (partial: {len(preds)} of 100 asked)" if len(preds) < 100 else "")
        L.append(row(label, [FE.perline(corpus, preds)], set(preds), note))
    L += ["", "## Learned models and baselines on the same lines (out-of-fold)", "", HEAD, SEP]
    for name in ("byt5", "qwen3-1.7b"):
        FE.MODEL[0] = name
        ss = [s for s in (1, 2, 3) if FE.complete("all", s)]
        if not ss:
            L.append(f"| {name} + LoRA | 0 | | no complete run set | | | | | | | |"); continue
        per = [FE.perline(corpus, {h: c[0] for h, c in FE.load_runs("all", s)["cands"].items() if h in hids}) for s in ss]
        L.append(row(f"{name} + LoRA r16, out-of-fold, seeds {ss}", per, hids))
    cl_path = os.path.join(FE.DIR, "classic_oof.json")
    if os.path.exists(cl_path):
        cl = json.load(open(cl_path, encoding="utf-8"))
        if "lexicon" in cl:                                   # the CRF predicts letter states, not a reading, so it has no row here
            L.append(row("lexicon baseline, out-of-fold", [FE.perline(corpus, {h: v["reading"] for h, v in cl["lexicon"].items() if h in hids})], hids))
    L.append(row("print as is (no change)", [FE.perline(corpus, {h: corpus[h]["original"] for h in hids})], hids))
    L += ["", "Rows are added as the saved answer files appear; OpenAI and Kimi rows are missing until their accounts have credit (11 Nov 2026).",
          "Refusals are the API's own stop reason (`refusal`), returned before any text: on 11 Nov 2026 Claude Fable 5.1 refused 78 of 100 zero-shot and 93 of 100 few-shot "
          "prompts, while Opus 5.5 and Sonnet 5.5 answered the same prompts; the refusal also fires on the system text with an English test sentence and is not tied to a "
          "poem line (`docs/plans/2026-11-10_model_candidates.md`, 11 Nov). The Fable row is therefore a format-compliance result, not a reading result.", ""]
    print(report.write("llm_rows.md", "\n".join(L)))


if __name__ == "__main__":
    main()
