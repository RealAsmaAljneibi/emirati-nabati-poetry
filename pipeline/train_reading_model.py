#!/usr/bin/env python3
"""
train_reading_model.py - the reading model the interface uses: ByT5 (Fine-Tashkeel) + LoRA r16 on q/k/v/o, trained on all 632 development
lines (train + val poems) for 12 fixed epochs, the median best epoch over the 15 full-size fold runs (results/folds_byt5.md). Settings are
those of the fold runs (lr 3e-4, batch 8, AdamW, weight decay 0.01). Test poems are never loaded for training and nothing is scored here;
the single test table is produced by pipeline/eval/final_test.py.
Output: data/models/byt5_reading/ (LoRA weights + meta.json; git-ignored). An existing model is kept unless --force.
--with-corrections also trains on the readings users confirmed in the interface (data/feedback/reading_corrections.jsonl), minus any
line whose printed text is a test line, so the test split stays unseen.
Usage: .venv/bin/python pipeline/train_reading_model.py [--seed 1] [--force] [--with-corrections]
"""
import argparse, json, os, random, shutil, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval"))
import lib
from common import ROOT

BASE = os.path.join(ROOT, "data/models/fine_tashkeel")
OUT = os.path.join(ROOT, "data/models/byt5_reading")
EPOCHS, R, LR, BS = 12, 16, 3e-4, 8


FEEDBACK = os.path.join(ROOT, "data/feedback/reading_corrections.jsonl")


def corrections(corpus):
    """interface corrections as training rows; lines that match a test hemistich (after normalisation) are dropped"""
    if not os.path.exists(FEEDBACK):
        return []
    test = {lib.norm(r["original"]) for r in corpus.values() if r["split"] == "test"}
    out, seen = [], set()
    for line in open(FEEDBACK, encoding="utf-8"):
        r = json.loads(line)
        key = lib.norm(r["original"])
        if r.get("reading") and key not in test and key not in seen:
            out.append({"original": r["original"], "reading": r["reading"], "split": "interface"})
            seen.add(key)
    return out


def main(seed, force, with_corrections=False):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    if os.path.exists(os.path.join(OUT, "adapter_config.json")) and not force:
        print("model exists:", OUT); return
    torch.manual_seed(seed); random.seed(seed)
    corpus = lib.load_corpus()
    rows = [r for r in corpus.values() if r["split"] in ("train", "val") and (r.get("reading") or "").strip()]
    assert not any(r["split"] == "test" for r in rows)
    if with_corrections:
        extra = corrections(corpus)
        print(f"interface corrections added: {len(extra)}")
        rows += extra
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(BASE)
    model = AutoModelForSeq2SeqLM.from_pretrained(BASE)
    model = get_peft_model(model, LoraConfig(r=R, lora_alpha=2 * R, lora_dropout=0.05, target_modules=["q", "k", "v", "o"], task_type="SEQ_2_SEQ_LM")).to(dev)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR, weight_decay=0.01)
    enc = lambda xs: tok([lib.norm(x) for x in xs], return_tensors="pt", padding=True, truncation=True, max_length=256)
    order = random.Random(seed).sample(rows, len(rows))
    t0, log = time.time(), []
    for ep in range(1, EPOCHS + 1):
        model.train(); random.shuffle(order); tot = 0
        for i in range(0, len(order), BS):
            b = order[i:i + BS]
            x = enc([e["original"] for e in b])
            y = tok([lib.norm(e["reading"]) for e in b], return_tensors="pt", padding=True, truncation=True, max_length=384).input_ids
            y[y == tok.pad_token_id] = -100
            loss = model(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), labels=y.to(dev)).loss
            loss.backward(); opt.step(); opt.zero_grad(); tot += loss.item() * len(b)
        log.append(round(tot / len(order), 4))
        print(f"epoch {ep} loss {log[-1]} t={time.time() - t0:.0f}s", flush=True)
    tmp = OUT + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    model.save_pretrained(tmp)
    json.dump({"base": "basharalrfooh/Fine-Tashkeel", "lora_r": R, "epochs": EPOCHS, "lr": LR, "batch": BS, "seed": seed, "device": dev,
               "train_lines": len(rows), "splits": ["train", "val"] + (["interface"] if with_corrections else []), "loss": log, "seconds": round(time.time() - t0)},
              open(os.path.join(tmp, "meta.json"), "w"), indent=1)
    shutil.rmtree(OUT, ignore_errors=True)
    os.replace(tmp, OUT)
    print("saved", OUT)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--force", action="store_true")
    ap.add_argument("--with-corrections", action="store_true")
    a = ap.parse_args()
    main(a.seed, a.force, a.with_corrections)
