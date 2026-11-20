#!/usr/bin/env python3
"""
fold_runs.py - one ByT5 + LoRA run on one fold with one seed (EVALUATION_PROTOCOL §2, §3). Trains on the 4 other folds of the development pool
(optionally a nested subset of n lines, for the learning curve), early-stops on the held-out fold's greedy CER (patience 3, best LoRA weights
kept; this makes the fold CER slightly optimistic, so the FINAL model uses the median best epoch over folds as a fixed epoch count instead),
then decodes the held-out fold with 4 beams (readings + beam scores) and 5 samples at temperature 1 (for the uncertainty scores).
Test is never touched: folds hold development poems only. Output: data/reports/folds/<tag>.json (git-ignored); an existing file is skipped.
Usage: python pipeline/eval/fold_runs.py --fold 0 --seed 1 [--n 100] [--r 16]   |   --all (queue: 5 folds x 3 seeds, full size)
       --curve (queue: sizes 100 200 300, 5 folds, seed per --seeds)
       --test (the single test run, EVALUATION_PROTOCOL §3.3: all 632 development lines, 12 fixed epochs = the median best epoch of the
       15 full-size fold runs, seeds per --seeds; decodes the test poems once per seed into byt5_r16_nall_ftest_s<seed>.json)
"""
import argparse, json, os, random, sys, time, copy
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, metrics
from common import ROOT

OUT = os.path.join(ROOT, "data/reports/folds")
MODEL = os.path.join(ROOT, "data/models/fine_tashkeel")


def tag_of(r, n, f, s):
    return f"byt5_r{r}_n{n if n else 'all'}_f{f}_s{s}"


def cer(rows, texts):
    d = sum(metrics.edit_distance(lib.norm(r["reading"]), lib.norm(t)) for r, t in zip(rows, texts))
    return d / max(1, sum(len(lib.norm(r["reading"])) for r in rows))


def run(f, seed, n=None, r=16, max_epochs=30, patience=3, lr=3e-4, bs=8, fixed_epochs=None):
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    from peft import LoraConfig, get_peft_model
    tag = tag_of(r, n, f, seed); path = os.path.join(OUT, tag + ".json")
    if os.path.exists(path):
        print("skip", tag); return
    os.makedirs(OUT, exist_ok=True)
    torch.manual_seed(seed); random.seed(seed)
    corpus = lib.load_corpus(); folds = F.load(corpus)
    if f == "test":
        tr = [r for r in corpus.values() if r["split"] in ("train", "val")]
        ho = [r for r in corpus.values() if r["split"] == "test"]
    else:
        tr, ho = F.fold_rows(corpus, folds, f)
    order = random.Random(seed).sample(tr, len(tr))
    sub = order[:n] if n else order
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL)
    model = get_peft_model(model, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, target_modules=["q", "k", "v", "o"], task_type="SEQ_2_SEQ_LM")).to(dev)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.01)
    enc = lambda xs: tok([lib.norm(x) for x in xs], return_tensors="pt", padding=True, truncation=True, max_length=256)

    def decode(rows, scores=False, **kw):
        out = []
        with torch.no_grad():
            for i in range(0, len(rows), 8):
                b = rows[i:i + 8]; x = enc([e["original"] for e in b])
                g = model.generate(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), max_new_tokens=300, **({'return_dict_in_generate': True, 'output_scores': True} if scores else {}), **kw)
                if not scores:
                    g = type('G', (), {'sequences': g})
                out.append((b, g))
        return out

    def greedy_cer():
        model.eval(); txt = []
        for b, g in decode(ho, num_beams=1, do_sample=False):
            txt += tok.batch_decode(g.sequences, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        return cer(ho, txt)

    t0 = time.time(); log, best, best_state, bad = [], (9.0, 0), None, 0
    for ep in range(1, (fixed_epochs or max_epochs) + 1):
        model.train(); random.shuffle(sub); tot = 0
        for i in range(0, len(sub), bs):
            b = sub[i:i + bs]
            x = enc([e["original"] for e in b]); y = tok([lib.norm(e["reading"]) for e in b], return_tensors="pt", padding=True, truncation=True, max_length=384).input_ids
            y[y == tok.pad_token_id] = -100
            loss = model(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), labels=y.to(dev)).loss
            loss.backward(); opt.step(); opt.zero_grad(); tot += loss.item() * len(b)
        c = None if fixed_epochs else greedy_cer()
        log.append({"epoch": ep, "loss": tot / len(sub), "heldout_cer": c}); print(tag, log[-1], f"t={time.time()-t0:.0f}s", flush=True)
        if fixed_epochs:
            continue
        if c < best[0] - 1e-4:
            best, bad = (c, ep), 0
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items() if "lora" in k}
        else:
            bad += 1
            if bad >= patience:
                break
    if best_state:
        model.load_state_dict(best_state, strict=False)
    model.eval()
    cands, scores = {}, {}
    t_dec = time.time()
    for b, g in decode(ho, scores=True, num_beams=4, num_return_sequences=4):
        txt = tok.batch_decode(g.sequences, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        ss = g.sequences_scores.tolist()
        for j, e in enumerate(b):
            cands[e["hid"]] = txt[4 * j:4 * j + 4]; scores[e["hid"]] = ss[4 * j:4 * j + 4]
    t_dec = (time.time() - t_dec) / max(1, len(ho))
    samples = {}
    torch.manual_seed(seed + 1000)
    for b, g in decode(ho, do_sample=True, temperature=1.0, top_k=0, num_return_sequences=5):
        txt = tok.batch_decode(g.sequences, skip_special_tokens=True, clean_up_tokenization_spaces=False)
        for j, e in enumerate(b):
            samples[e["hid"]] = txt[5 * j:5 * j + 5]
    secs = time.time() - t0
    json.dump({"tag": tag, "fold": f, "seed": seed, "n_train": len(sub), "r": r, "lr": lr, "bs": bs, "device": dev, "best_epoch": best[1] or fixed_epochs, "epochs_run": len(log),
               "fixed_epochs": fixed_epochs, "log": log, "seconds": round(secs), "seconds_per_hemistich_beam4": round(t_dec, 4), "cands": cands, "beam_scores": scores, "samples": samples},
              open(path, "w"), ensure_ascii=False)
    print("done", tag, "best epoch", best, f"{secs:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--n", type=int); ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--curve", action="store_true"); ap.add_argument("--test", action="store_true"); ap.add_argument("--seeds", default="1,2,3")
    a = ap.parse_args()
    seeds = [int(x) for x in a.seeds.split(",")]
    if a.test:
        for s in seeds:
            run("test", s, None, a.r, fixed_epochs=12)
    elif a.all:
        for s in seeds:
            for f in range(5):
                run(f, s, None, a.r)
    elif a.curve:
        for s in seeds:
            for n in (100, 200, 300):
                for f in range(5):
                    run(f, s, n, a.r)
    else:
        run(a.fold, a.seed, a.n, a.r)
