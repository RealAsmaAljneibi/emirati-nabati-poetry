#!/usr/bin/env python3
"""
reading_models.py - T4: printed hemistich -> phonetic reading with tashkeel.
  lexicon : word lexicon from TRAIN (printed word -> most frequent read word, aligned only where word counts agree); OOV words copied.
  byt5    : basharalrfooh/Fine-Tashkeel (ByT5-base size) + LoRA (r 8 / 16), fine-tuned on train readings.
Scores: reading exact / CER (NFC-normalised), and the downstream wazn / qāfiya verdict from the predicted reading through the
rule-based scanner (poem scope and single-bayt scope), each with and without the Expert Rules post-filter (R1/R2/F1 on the full
reading; for ByT5 the best of the beam that passes). Evaluated on VAL only. Test is touched only by final_test.py.
Usage: python pipeline/eval/reading_models.py lexicon | byt5 --r 8 --n 316 [--epochs 12] | report
"""
import argparse, collections, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib, report
from common import ROOT

PREDS = os.path.join(ROOT, "data/reports/preds")
MODEL = os.path.join(ROOT, "data/models/fine_tashkeel")
FALLBACK = os.path.join(ROOT, "data/models/byt5-small")
COLS = ["reading_exact", "reading_cer", "verdict_wazn_acc", "verdict_qafiya_acc", "broken_P", "broken_R", "broken_F1"]


def key(word):
    return "".join(c for c in word if lib.is_letter(c) and c != "ـ")


# ------------------------------------------------------------------ lexicon baseline
def build_lexicon(train):
    cnt = collections.defaultdict(collections.Counter)
    for r in train:
        ow, rw = r["original"].split(), lib.norm(r["reading"]).split()
        if len(ow) == len(rw):
            for a, b in zip(ow, rw):
                cnt[key(a)][b] += 1
    return {k: c.most_common(1)[0][0] for k, c in cnt.items() if k}


def lexicon_predict(lex, rows):
    out = {}
    for r in rows:
        out[r["hid"]] = [" ".join(lex.get(key(w), w) for w in r["original"].split())]
    return out


# ------------------------------------------------------------------ scoring
def score(rows_by_set, cands, corpus, name):
    """cands: {hid: [reading candidates, best first]}. -> list of (label, metrics) for 4 variants x 3 sets; also saved to PREDS"""
    os.makedirs(PREDS, exist_ok=True)
    out = {}
    for filt in (False, True):
        chosen = {}
        for hid, cs in cands.items():
            chosen[hid] = lib.postfilter_reading(cs, corpus[hid]["original"])[0] if filt else cs[0]
        for scope in ("poem", "bayt"):
            vd = lib.verdicts_from_readings(corpus, chosen, scope)
            preds = {h: {"reading": chosen[h], "verdict": vd.get(h)} for h in chosen}
            for sname, rows in rows_by_set.items():
                m = lib.evaluate(rows, {h: p for h, p in preds.items() if p["verdict"] is not None})
                out[(filt, scope, sname)] = m
        json.dump(chosen, open(os.path.join(PREDS, f"{name}{'_pf' if filt else ''}.json"), "w"), ensure_ascii=False)
    return out


def section(name, title, res, oov):
    L = [f"## {title}", ""]
    for filt in (False, True):
        for scope in ("poem", "bayt"):
            L += [f"### {name}, {'with' if filt else 'without'} Expert Rules post-filter, verdict scope: {'whole poem' if scope == 'poem' else 'single bayt (no poem context)'}", "",
                  report.table([(s, res[(filt, scope, s)]) for s in lib.SETS], COLS), ""]
    return "\n".join(L)


def setup():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    train = [r for r in corpus.values() if r["split"] == "train"]
    return corpus, train, lib.subsets(corpus, "val")


def run_lexicon():
    corpus, train, sets = setup()
    lex = build_lexicon(train)
    cands = lexicon_predict(lex, sets["full"])
    res = score(sets, cands, corpus, "lexicon")
    open(os.path.join(PREDS, "lexicon_summary.json"), "w").write(json.dumps({"lexicon_types": len(lex)}))
    out = f"**Lexicon baseline**: {len(lex)} word types from {len(train)} train lines; OOV words copied unchanged.\n\n" + section("lexicon", "Lexicon lookup baseline (val)", res, None)
    open(os.path.join(PREDS, "section_lexicon.md"), "w").write(out)
    print(out[:1500])


# ------------------------------------------------------------------ ByT5 + LoRA
def run_byt5(r, n, epochs, lr, bs, tag=None, seed=1, split="val"):
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    from peft import LoraConfig, get_peft_model
    torch.manual_seed(seed); random.seed(seed)
    path = MODEL if os.path.exists(os.path.join(MODEL, "pytorch_model.bin")) else FALLBACK
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    corpus, train, _ = setup()
    sets = lib.subsets(corpus, split)
    sub = random.Random(seed).sample(train, n) if n < len(train) else train
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSeq2SeqLM.from_pretrained(path)
    model = get_peft_model(model, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, target_modules=["q", "k", "v", "o"], task_type="SEQ_2_SEQ_LM")).to(dev)
    ntrain = sum(p.numel() for p in model.parameters() if p.requires_grad)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)
    enc = lambda xs: tok([lib.norm(x) for x in xs], return_tensors="pt", padding=True, truncation=True, max_length=256)
    t0 = time.time(); loss_log = []
    for ep in range(epochs):
        model.train(); random.shuffle(sub); tot = 0
        for i in range(0, len(sub), bs):
            b = sub[i:i + bs]
            x = enc([e["original"] for e in b]); y = tok([lib.norm(e["reading"]) for e in b], return_tensors="pt", padding=True, truncation=True, max_length=384).input_ids
            y[y == tok.pad_token_id] = -100
            loss = model(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), labels=y.to(dev)).loss
            loss.backward(); opt.step(); opt.zero_grad(); tot += loss.item() * len(b)
        loss_log.append(tot / len(sub)); print(f"epoch {ep+1} loss {loss_log[-1]:.4f} t={time.time()-t0:.0f}s", flush=True)
    model.eval(); cands = {}
    rows = sets["full"]
    with torch.no_grad():
        for i in range(0, len(rows), 8):
            b = rows[i:i + 8]; x = enc([e["original"] for e in b])
            o = model.generate(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), max_new_tokens=300, num_beams=4, num_return_sequences=4)
            txt = tok.batch_decode(o, skip_special_tokens=True, clean_up_tokenization_spaces=False)
            for j, e in enumerate(b):
                cands[e["hid"]] = txt[4 * j:4 * j + 4]
    name = tag or f"byt5_r{r}_n{n}"
    res = score(sets, cands, corpus, name)
    meta = {"name": name, "r": r, "n": n, "epochs": epochs, "lr": lr, "bs": bs, "device": dev, "base": os.path.basename(path),
            "trainable_params": ntrain, "loss": loss_log, "seconds": round(time.time() - t0)}
    out = f"**{name}**: base `{meta['base']}`, LoRA r={r} (alpha {2*r}, q/k/v/o), {ntrain:,} trainable parameters, {n} train lines, {epochs} epochs, lr {lr}, batch {bs}, device {dev}, {meta['seconds']} s. Final train loss {loss_log[-1]:.3f}.\n\n" + section(name, f"ByT5 + LoRA {name} (val)", res, None)
    open(os.path.join(PREDS, f"section_{name}.md"), "w").write(out)
    json.dump({**meta, "cer_full": res[(False, "poem", "full")]["reading_cer"][0], "wazn_full": res[(False, "poem", "full")]["verdict_wazn_acc"][0]}, open(os.path.join(PREDS, f"meta_{name}.json"), "w"))
    print(json.dumps({k: meta[k] for k in ("name", "seconds", "trainable_params")}), "CER", res[(False, "poem", "full")]["reading_cer"][0])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--r", type=int, default=8); ap.add_argument("--n", type=int, default=316)
    ap.add_argument("--epochs", type=int, default=12); ap.add_argument("--lr", type=float, default=3e-4); ap.add_argument("--bs", type=int, default=8)
    ap.add_argument("--tag"); a = ap.parse_args()
    if a.cmd == "lexicon":
        run_lexicon()
    elif a.cmd == "byt5":
        run_byt5(a.r, a.n, a.epochs, a.lr, a.bs, a.tag)
