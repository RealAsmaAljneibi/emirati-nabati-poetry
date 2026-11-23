#!/usr/bin/env python3
"""
fold_classic.py - the classical rows on the same 5 folds: lexicon baseline (readings) and feature CRF (letter states with marginals), full size.
Both are deterministic given the fold, so seeds do not change them (stated in the report). Saves out-of-fold predictions and the uncertainty
inputs: lexicon = share of out-of-vocabulary words of the line; CRF = 1 - smallest per-letter max marginal and mean per-letter entropy.
Output: data/reports/folds/classic_oof.json. Test is never touched.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, reading_models as rm, crf_baseline as cb
from common import ROOT


def main():
    corpus = lib.load_corpus(); folds = F.load(corpus)
    out = {"lexicon": {}, "crf": {}}
    for f in range(F.K):
        tr, ho = F.fold_rows(corpus, folds, f)
        lex = rm.build_lexicon(tr)
        for r in ho:
            words = [rm.key(w) for w in r["original"].split()]
            out["lexicon"][r["hid"]] = {"reading": " ".join(lex.get(rm.key(w), w) for w in r["original"].split()),
                                        "oov": sum(1 for w in words if w and w not in lex) / max(1, len([w for w in words if w])), "fold": f}
        crf = cb.fit(tr, False, 0.3, 0.1)
        X = [cb.feats(r, False) for r in ho]
        for r, pred, marg in zip(ho, crf.predict(X), crf.predict_marginals(X)):
            mx = [max(m.values()) for m in marg]
            ent = [-sum(p * math.log(p) for p in m.values() if p > 0) for m in marg]
            out["crf"][r["hid"]] = {"states": list(pred), "u_min_marginal": 1 - min(mx) if mx else 0.0, "u_entropy": sum(ent) / max(1, len(ent)), "fold": f}
        print("fold", f, "done", flush=True)
    os.makedirs(os.path.join(ROOT, "data/reports/folds"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "data/reports/folds/classic_oof.json"), "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
