"""
fold_eval.py - per-line scoring of out-of-fold ByT5 predictions (shared by fold_report.py and uq.py). Rule-based scanner only; no LLM.
A "run set" is the 5 fold files of one (n, seed): data/reports/folds/byt5_r16_n{n}_f{f}_s{seed}.json.
"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, metrics, letters, poem_metrics as PM
from common import ROOT
from emirati_poetry.wazn import engine

DIR = os.path.join(ROOT, "data/reports/folds")
_gold_metrical = {}
_gold_tail = {}
_LIC = []


def licensed():
    """edge vowel letters the owner's readings add or drop (letters.learn on the development pool), cached"""
    if not _LIC:
        c = lib.load_corpus()
        _LIC.append(letters.learn([(r['original'], r['reading']) for r in c.values() if r['split'] != 'test' and r['reading']], 10)[1])
    return _LIC[0]


MODEL = [os.environ.get("FOLD_MODEL", "byt5")]      # run-file prefix: byt5 (fold_runs.py) or qwen3-1.7b (fold_runs_causal.py)


def run_files(n, seed, r=16):
    return [os.path.join(DIR, f"{MODEL[0]}_r{r}_n{n}_f{f}_s{seed}.json") for f in range(F.K)]


def complete(n, seed, r=16):
    return all(os.path.exists(p) for p in run_files(n, seed, r))


def load_runs(n, seed, r=16):
    """-> dict with merged cands / beam_scores / samples over the 5 folds, plus meta list"""
    out = {"cands": {}, "beam_scores": {}, "samples": {}, "meta": []}
    for p in run_files(n, seed, r):
        d = json.load(open(p, encoding="utf-8"))
        for k in ("cands", "beam_scores", "samples"):
            out[k].update(d[k])
        out["meta"].append({k: d.get(k) for k in ("fold", "best_epoch", "epochs_run", "seconds", "seconds_per_hemistich_beam4", "n_train")})
    return out


def metrical(reading, row):
    s = engine.scan_line({"id": row["hid"], "position": row["position"], "reading": reading, "original": row["original"], "source": "owner"})
    return s["metrical"]


def skeleton(text):
    return "".join(c for c in text if lib.is_letter(c) and c != "ـ")


def perline(corpus, readings, postfilter_cands=None):
    """readings: {hid: predicted reading}. -> {hid: record}; verdicts by the whole-poem scan of the held-out poems"""
    vd = lib.verdicts_from_readings(corpus, readings, "poem")
    out = {}
    for hid, rd in readings.items():
        row = corpus[hid]
        if hid not in vd or row["gold_verdict"] is None:
            continue
        g, p = lib.norm(row["reading"]), lib.norm(rd)
        if hid not in _gold_metrical:
            _gold_metrical[hid] = metrical(row["reading"], row)
        pm = metrical(rd, row)
        sk_o, sk_p = skeleton(row["original"]), skeleton(rd)
        gb = row["gold_verdict"]["wazn"] != "salim"; pb = vd[hid]["wazn"] != "salim"
        st = lib.states_from_reading(row, rd) if row["states"] else None
        rep = any(p.count(p[i:i + 3]) >= 4 for i in range(0, max(1, len(p) - 3), 3)) if len(p) > 9 else False
        td, tl = letters.distance(row["reading"], rd, licensed())
        mc, mn_, gs, sh, sx = letters.mark_errors(row["reading"], rd)
        nsd = metrics.edit_distance("".join(g.split()), "".join(p.split()))
        if hid not in _gold_tail:
            _gold_tail[hid] = (PM.sound_tail(row["reading"], row["original"]), PM.letters_tail(row["reading"], row["original"]))
        gt, gl = _gold_tail[hid]
        pt, pl = PM.sound_tail(rd, row["original"]), PM.letters_tail(rd, row["original"])
        fit = None if vd[hid]["wazn"] is None else vd[hid]["wazn"] == "salim"      # sound by the engine against the poem's class (licences and the zihaf layer as in the gold scan)
        out[hid] = {"mcost": mc, "mn": mn_, "sk_gold": gs, "sk_hit": sh, "sk_extra": sx, "tdist": td, "tlen": tl, "nsdist": nsd, "nslen": len("".join(g.split())), "poem": row["poem_id"], "clean": row["clean"], "dist": metrics.edit_distance(g, p), "len": len(g), "exact": int(g == p),
                    "med": metrics.metrical_edit_distance(pm, _gold_metrical[hid]), "v_ok": int(vd[hid]["wazn"] == row["gold_verdict"]["wazn"]),
                    # 12 Nov 2026, poem-level: distance to the class reference, the tolerant distance, the fit flag, the rhyme sound and the rhyme verdict
                    "cmed": PM.class_distance(pm, vd[hid].get("allowed")), "tmed": PM.tolerant_med(pm, _gold_metrical[hid], vd[hid].get("allowed")),
                    "bdist": PM.beat_distance(pm, _gold_metrical[hid]), "beats": PM.beat_recall(pm, _gold_metrical[hid]),
                    "fit": None if fit is None else int(bool(fit)), "q_ok": int(vd[hid]["qafiya"] == row["gold_verdict"]["qafiya"]),
                    "rh_ok": None if not gt else int(pt == gt), "rl_ok": None if not gl else int(pl == gl),
                    "gold_broken": int(gb), "pred_broken": int(pb), "flags": len(vd[hid]["flags"]),
                    "state_exact": None if st is None else metrics.line_exact(row["states"], st),
                    "leak": int(metrics.edit_distance(sk_o, sk_p) > 0.5 * max(1, len(sk_o))), "degenerate": int(len(p) > 2 * max(1, len(g)) + 10 or rep),
                    "glen": len(g)}
    return out


def poet_disjoint_lines(corpus, folds):
    """hids whose poem's poet has no poem in the training folds of that line's held-out fold"""
    poet = F.poet_of(corpus)
    out = set()
    for f in range(F.K):
        tr, ho = F.fold_rows(corpus, folds, f)
        seen = {poet[r["poem_id"]] for r in tr}
        out |= {r["hid"] for r in ho if poet[r["poem_id"]] not in seen}
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def summarise(recs):
    """list of per-line records (one seed) -> metric dict"""
    n = len(recs)
    if not n:
        return {}
    gold = [r["gold_broken"] for r in recs]; pred = [r["pred_broken"] for r in recs]
    rb, rs, ok = metrics.collapse_guard(gold, pred)
    se = [r["state_exact"] for r in recs if r["state_exact"] is not None]
    return {"n": n, "mark_err": sum(r["mcost"] for r in recs) / max(1, sum(r["mn"] for r in recs)), "sukun_recall": sum(r["sk_hit"] for r in recs) / max(1, sum(r["sk_gold"] for r in recs)), "extra_sukun": sum(r["sk_extra"] for r in recs) / max(1, sum(r["mn"] for r in recs)), "tcer": sum(r["tdist"] for r in recs) / max(1, sum(r["tlen"] for r in recs)), "nscer": sum(r["nsdist"] for r in recs) / max(1, sum(r["nslen"] for r in recs)), "cer": sum(r["dist"] for r in recs) / max(1, sum(r["len"] for r in recs)), "exact": sum(r["exact"] for r in recs) / n,
            "med": sum(r["med"] for r in recs if r["med"] is not None) / max(1, sum(1 for r in recs if r["med"] is not None)),
            "cmed": _mean([r.get("cmed") for r in recs]), "tmed": _mean([r.get("tmed") for r in recs]), "fit_rate": _mean([r.get("fit") for r in recs]),
            "beat_dist": _mean([r.get("bdist") for r in recs]),
            "long_beat_recall": sum(r["beats"]["long_hit"] for r in recs if r.get("beats")) / max(1, sum(r["beats"]["long_gold"] for r in recs if r.get("beats"))),
            "short_beat_recall": sum(r["beats"]["short_hit"] for r in recs if r.get("beats")) / max(1, sum(r["beats"]["short_gold"] for r in recs if r.get("beats"))),
            "rhyme_acc": _mean([r.get("rh_ok") for r in recs]), "rhyme_letters_acc": _mean([r.get("rl_ok") for r in recs]), "qafiya_acc": _mean([r.get("q_ok") for r in recs]),
            "verdict_acc": sum(r["v_ok"] for r in recs) / n, "mcc": metrics.mcc(gold, pred), "bal_acc": metrics.balanced_accuracy(gold, pred),
            "recall_broken": rb, "recall_sound": rs, "collapse_ok": ok, "state_exact": sum(se) / len(se) if se else float("nan"),
            "leaks": sum(r["leak"] for r in recs), "degenerate": sum(r["degenerate"] for r in recs),
            "always_sound_acc": 1 - sum(gold) / n, "n_broken": sum(gold)}
