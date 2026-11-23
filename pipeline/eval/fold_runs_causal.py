#!/usr/bin/env python3
"""
fold_runs_causal.py - the fold_runs.py protocol for a decoder-only open-weight model (10 Nov 2026, owner: "install also Qwen"; the model is the
Qwen3-1.7B of her course notebooks). Same folds, seeds, LoRA rank, optimiser, batch, early stopping (greedy CER on the held-out fold, patience 3),
4-beam decode with scores and 5 temperature-1 samples; same JSON layout, so fold_eval / fold_report / uq read it with model="qwen3-1.7b".
The printed line is given as a prompt and the reading is the continuation; the loss is on the reading tokens only. No chat template, no thinking.
Test is never touched. Output: data/reports/folds/qwen3-1.7b_r<r>_n<n>_f<f>_s<s>.json (git-ignored); an existing file is skipped.
Usage: python pipeline/eval/fold_runs_causal.py --fold 0 --seed 1 [--n 100] [--r 16]   |   --all (5 folds x 3 seeds)
"""
import argparse, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F
from fold_runs import OUT, cer
from common import ROOT

HF_ID = "Qwen/Qwen3-1.7B"
NAME = "qwen3-1.7b"
PROMPT = "Printed: {}\nReading:"          # the reading follows, then end-of-text


def tag_of(r, n, f, s):
    return f"{NAME}_r{r}_n{n if n else 'all'}_f{f}_s{s}"


def run(f, seed, n=None, r=16, max_epochs=30, patience=3, lr=3e-4, bs=8, fixed_epochs=None):
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from peft import LoraConfig, get_peft_model
    tag = tag_of(r, n, f, seed); path = os.path.join(OUT, tag + ".json")
    if os.path.exists(path):
        print("skip", tag); return
    os.makedirs(OUT, exist_ok=True)
    torch.manual_seed(seed); random.seed(seed)
    corpus = lib.load_corpus(); folds = F.load(corpus)
    tr, ho = F.fold_rows(corpus, folds, f)
    order = random.Random(seed).sample(tr, len(tr))
    sub = order[:n] if n else order
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(HF_ID); tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(HF_ID, dtype=torch.float32)
    model = get_peft_model(model, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"], task_type="CAUSAL_LM")).to(dev)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.01)
    eos = tok.eos_token

    def batch(rows):
        """left-padded prompt+reading token ids and labels (-100 on the prompt and the padding)"""
        ids, labs = [], []
        for e in rows:
            p = tok(PROMPT.format(lib.norm(e["original"])), add_special_tokens=False).input_ids
            t = tok(" " + lib.norm(e["reading"]) + eos, add_special_tokens=False).input_ids
            ids.append(p + t); labs.append([-100] * len(p) + t)
        L = max(map(len, ids))
        x = torch.tensor([[tok.pad_token_id] * (L - len(i)) + i for i in ids])
        m = torch.tensor([[0] * (L - len(i)) + [1] * len(i) for i in ids])
        y = torch.tensor([[-100] * (L - len(l)) + l for l in labs])
        return x.to(dev), m.to(dev), y.to(dev)

    def decode(rows, scores=False, **kw):
        out = []
        with torch.no_grad():
            for i in range(0, len(rows), 8):
                b = rows[i:i + 8]
                x = tok([PROMPT.format(lib.norm(e["original"])) for e in b], return_tensors="pt", padding=True, add_special_tokens=False)
                g = model.generate(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), max_new_tokens=160, pad_token_id=tok.pad_token_id,
                                   **({'return_dict_in_generate': True, 'output_scores': True} if scores else {}), **kw)
                seqs = g.sequences if scores else g
                new = seqs[:, x.input_ids.shape[1]:]
                txt = [t.strip() for t in tok.batch_decode(new, skip_special_tokens=True)]
                out.append((b, txt, g.sequences_scores.tolist() if scores and hasattr(g, "sequences_scores") else None))
        return out

    def greedy_cer():
        model.eval(); txt = []
        for b, t, _ in decode(ho, num_beams=1, do_sample=False):
            txt += t
        return cer(ho, txt)

    t0 = time.time(); log, best, best_state, bad = [], (9.0, 0), None, 0
    for ep in range(1, (fixed_epochs or max_epochs) + 1):
        model.train(); random.shuffle(sub); tot = 0
        for i in range(0, len(sub), bs):
            b = sub[i:i + bs]; x, m, y = batch(b)
            loss = model(input_ids=x, attention_mask=m, labels=y).loss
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
    for b, txt, ss in decode(ho, scores=True, num_beams=4, num_return_sequences=4):
        for j, e in enumerate(b):
            cands[e["hid"]] = txt[4 * j:4 * j + 4]; scores[e["hid"]] = ss[4 * j:4 * j + 4]
    t_dec = (time.time() - t_dec) / max(1, len(ho))
    samples = {}
    torch.manual_seed(seed + 1000)
    for b, txt, _ in decode(ho, do_sample=True, temperature=1.0, top_k=0, top_p=1.0, num_return_sequences=5):
        for j, e in enumerate(b):
            samples[e["hid"]] = txt[5 * j:5 * j + 5]
    secs = time.time() - t0
    json.dump({"tag": tag, "model": HF_ID, "fold": f, "seed": seed, "n_train": len(sub), "r": r, "lr": lr, "bs": bs, "device": dev, "best_epoch": best[1] or fixed_epochs,
               "epochs_run": len(log), "fixed_epochs": fixed_epochs, "log": log, "seconds": round(secs), "seconds_per_hemistich_beam4": round(t_dec, 4),
               "cands": cands, "beam_scores": scores, "samples": samples}, open(path, "w"), ensure_ascii=False)
    print("done", tag, "best epoch", best, f"{secs:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--n", type=int); ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--seeds", default="1,2,3")
    a = ap.parse_args()
    if a.all:
        # one process per run: in a single process the MPS memory grows run after run (24 GB and swapping by the fourth run, 11 Nov 2026)
        import subprocess
        for s in [int(x) for x in a.seeds.split(",")]:
            for f in range(5):
                if os.path.exists(os.path.join(OUT, tag_of(a.r, None, f, s) + ".json")):
                    print("skip", tag_of(a.r, None, f, s), flush=True); continue
                subprocess.run([sys.executable, os.path.abspath(__file__), "--fold", str(f), "--seed", str(s), "--r", str(a.r)], check=False)
    else:
        run(a.fold, a.seed, a.n, a.r)
