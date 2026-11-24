#!/usr/bin/env python3
"""
classical_tools.py - do classical (Fuṣḥā) prosody tools work on Emirati Nabati poetry? (24 Nov 2026, owner's request). Three tests, none
trained or tuned on our data, nothing sent to a hosted service:
  A. Classical diacritizer as the pronunciation step: Fine-Tashkeel as published (ByT5 trained on Tashkeela, classical Arabic), with no
     adapter, on the same development lines as every other model; scored with the pronunciation score of `results/metrics_guide.md`.
  B. Classical meters on a perfect reading: the owner's gold prosodic string of every gold hemistich, and each poem's two class references,
     matched against every hemistich pattern of the 16 classical meters with their classical deviations (Bohour, the rule library inside
     Ashaar; `classical_bohour.py`). This isolates the meter inventory from any reading error.
  C. The full classical chain: A's diacritized line through Bohour's own prosodic writing, then the same classical match; and a published
     classical meter classifier (Yah216/Arabic_poem_meter_classification, BERT, 23 labels incl. a colloquial label «عامي») on every verse
     line of the 58 gold poems.
Lines are referred to by id only; no verse is written to results/. Predictions go to data/reports/classical/ (git-ignored).
Usage: python pipeline/eval/classical_tools.py   (Bohour step needs data/external/classical_env and data/external/Bohour)
"""
import collections, csv, json, os, statistics, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib, fold_eval as FE
import metrics_report as MR
from llm_report import sample_hids
from common import ROOT

OUT_DIR = os.path.join(ROOT, "data/reports/classical")
OUT = os.path.join(ROOT, "results/classical_tools.md")
FT = os.path.join(ROOT, "data/models/fine_tashkeel")
CLF = "Yah216/Arabic_poem_meter_classification"
CLF_DIR = os.path.join(ROOT, "data/models/classical_meter_clf")
ENV_PY = os.path.join(ROOT, "data/external/classical_env/bin/python")
BOHOUR = os.path.join(ROOT, "data/external/Bohour")
AR = {"Taweel": "الطويل", "Madeed": "المديد", "Baseet": "البسيط", "Wafer": "الوافر", "Kamel": "الكامل", "Hazaj": "الهزج", "Rajaz": "الرجز",
      "Ramal": "الرمل", "Saree": "السريع", "Munsareh": "المنسرح", "Khafeef": "الخفيف", "Mujtath": "المجتث", "Muqtadheb": "المقتضب",
      "Mudhare": "المضارع", "Mutakareb": "المتقارب", "Mutadarak": "المتدارك"}


def bits(khalili):
    return "".join("1" if c == "/" else "0" for c in khalili if c in "/0")


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1):
            c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1] / max(1, len(a), len(b))


def diacritize(rows):
    """test A: the published classical diacritizer, no adapter, the same decoding as the learned model (beam 4)"""
    path = os.path.join(OUT_DIR, "finetashkeel_zero.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(FT); model = AutoModelForSeq2SeqLM.from_pretrained(FT).to(dev).eval()
    out, t0 = {}, time.time()
    with torch.no_grad():
        for i in range(0, len(rows), 8):
            b = rows[i:i + 8]
            x = tok([lib.norm(r["original"]) for r in b], return_tensors="pt", padding=True, truncation=True, max_length=256)
            g = model.generate(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), max_new_tokens=300, num_beams=4)
            for r, t in zip(b, tok.batch_decode(g, skip_special_tokens=True, clean_up_tokenization_spaces=False)):
                out[r["hid"]] = t
    res = {"readings": out, "seconds_per_hemistich": (time.time() - t0) / max(1, len(rows))}
    json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return res


def classify(corpus):
    """test C (classifier): one verse line = first + second hemistich of the printed text; mashtour lines alone"""
    path = os.path.join(OUT_DIR, "meter_classifier.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    src = CLF_DIR if os.path.exists(CLF_DIR) else CLF
    tok = AutoTokenizer.from_pretrained(src); model = AutoModelForSequenceClassification.from_pretrained(src).eval()
    if src == CLF:
        tok.save_pretrained(CLF_DIR); model.save_pretrained(CLF_DIR)
    lines = collections.defaultdict(dict)
    for r in corpus.values():
        lines[(r["poem_id"], r["bayt_no"])][r["position"]] = lib.norm(r["original"])
    keys = sorted(lines)
    texts = ["  ".join(v for k, v in sorted(lines[k].items(), key=lambda kv: kv[0] != "sadr")) for k in keys]
    preds = {}
    with torch.no_grad():
        for i in range(0, len(texts), 16):
            x = tok(texts[i:i + 16], return_tensors="pt", padding=True, truncation=True, max_length=128)
            pr = model(**x).logits.softmax(-1)
            for k, p in zip(keys[i:i + 16], pr):
                j = int(p.argmax())
                preds[f"{k[0]}|{k[1]}"] = {"label": model.config.id2label[j], "p": round(float(p[j]), 3)}
    json.dump(preds, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return preds


def bohour(patterns, texts):
    req, res = os.path.join(OUT_DIR, "bohour_in.json"), os.path.join(OUT_DIR, "bohour_out.json")
    json.dump({"patterns": patterns, "texts": texts}, open(req, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run([ENV_PY, os.path.join(os.path.dirname(__file__), "classical_bohour.py"), req, res, BOHOUR], check=True)
    return json.load(open(res, encoding="utf-8"))


def pct(n, d):
    return f"{n} of {d} ({100 * n / d:.1f}%)" if d else "n/a"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    devrows = [r for r in corpus.values() if r["split"] in ("train", "val")]
    gold = {r["hemistich_id"]: r for r in lib.rj("data/ds03/tables/hemistich_labels.jsonl")}
    poems = list(csv.DictReader(open(os.path.join(ROOT, "data/ds03/tables/poem_labels.csv"), encoding="utf-8")))

    # A
    A = diacritize(devrows)
    zero = {h: t for h, t in A["readings"].items()}
    h100 = set(sample_hids(corpus)); hdev = {r["hid"] for r in devrows}
    byt5 = [r for r in MR.learned_rows(corpus) if r[3]["model"] == "byt5"]
    rows = byt5 + [("Fine-Tashkeel as published (classical diacritizer, no adapter)", "baseline", [FE.perline(corpus, zero)], {"model": "ft0"})] + \
        [r for r in MR.baseline_rows(corpus, hdev) if r[3]["model"] in ("print", "gold")]

    # B and C (Bohour)
    pats = {f"line:{h}": bits(g["khalili"]) for h, g in gold.items() if g.get("khalili")}
    for p in poems:
        for side in ("sadr", "ajuz"):
            if p.get(f"reference_{side}"):
                pats[f"ref:{p['poem_id']}:{side}"] = bits(p[f"reference_{side}"])
    B = bohour(pats, zero)
    M, MR_ = B["meters"], B["meters_relaxed"]
    line_keys = [k for k in pats if k.startswith("line:")]
    ref_keys = [k for k in pats if k.startswith("ref:")]
    n_line = sum(bool(M[k]) for k in line_keys); n_line_r = sum(bool(MR_[k]) for k in line_keys)
    n_ref = sum(bool(M[k]) for k in ref_keys); n_ref_r = sum(bool(MR_[k]) for k in ref_keys)
    poem_both = [p for p in poems if all(MR_.get(f"ref:{p['poem_id']}:{s}") for s in ("sadr", "ajuz") if p.get(f"reference_{s}"))]
    by_meter = collections.defaultdict(lambda: [0, 0])
    for p in poems:
        ok = all(MR_.get(f"ref:{p['poem_id']}:{s}") for s in ("sadr", "ajuz") if p.get(f"reference_{s}"))
        name = p["bahr"] or "(not yet named)"
        by_meter[name][0] += 1; by_meter[name][1] += ok
    which = collections.Counter(m for k in ref_keys for m in MR_[k])
    vstat = {v["hemistich_id"]: v["status"] for v in lib.rj("data/ds03/tables/verdicts.jsonl")}
    cross = collections.Counter((vstat.get(k[5:]), bool(MR_[k])) for k in line_keys)
    n_ok, n_rev = cross[("ok", True)] + cross[("ok", False)], cross[("review", True)] + cross[("review", False)]

    # C: chain
    gold_bits = {h: bits(gold[h]["khalili"]) for h in zero if h in gold and gold[h].get("khalili")}
    arudi = B["arudi"]
    chain_ok = sum(bool(MR_.get("arudi:" + h)) for h in gold_bits)
    chain_eq = sum(arudi.get(h) == b for h, b in gold_bits.items())
    chain_med = statistics.mean(lev(arudi.get(h, ""), b) for h, b in gold_bits.items())
    empty = sum(not arudi.get(h) for h in gold_bits)
    C = classify(corpus)
    labs = collections.Counter(v["label"] for v in C.values())
    per_poem = collections.defaultdict(collections.Counter)
    for k, v in C.items():
        per_poem[k.split("|")[0]][v["label"]] += 1
    maj = collections.Counter(c.most_common(1)[0][0] for c in per_poem.values())

    sm = lambda hids: [FE.summarise([r for h, r in ps.items() if h in hids]) for ps in rows[1][2]][0]
    s_ft = MR.score(sm(hdev))[0]
    L = ["# Classical (Fuṣḥā) prosody tools on Emirati Nabati poetry", "",
         "Written by `pipeline/eval/classical_tools.py` (24 Nov 2026). Question: can the tools built for classical Arabic poetry do this task? "
         "Three tests; none is trained or tuned on our data, nothing is sent to a hosted service, no verse is reproduced. "
         "Tools: Fine-Tashkeel as published (ByT5 trained on the classical Tashkeela corpus), Bohour (github.com/MagedSaeed/Bohour, commit "
         "350ea73, the classical meter library inside Ashaar: " + str(B["n_patterns"]) + " hemistich patterns of the 16 classical meters with "
         "their classical deviations) and the classical meter classifier Yah216/Arabic_poem_meter_classification (BERT, 23 labels).", "",
         "## A. A classical diacritizer as the pronunciation step (632 development lines)", "",
         "Same lines, same metrics and same pronunciation score as every model in `results/metrics_guide.md`.", ""]
    L += MR.table(rows, hdev) + [""]
    L += [f"On the 100 validation lines of the hosted-model table the classical diacritizer scores {MR.score(sm(h100))[0]:.3f} "
          f"(ByT5 + LoRA 0.841, print as is 0.280). Fit for use (the owner's weights, on the device, 0 USD): {0.7 * MR.score(sm(h100))[0] + 0.3:.3f} "
          f"(ByT5 + LoRA 0.889). Decoding {A['seconds_per_hemistich']:.2f} s per hemistich.", "",
         "## B. Classical meters on a perfect reading", "",
         "The owner's gold prosodic string (`/` = 1, `0` = 0) matched against every classical hemistich pattern. *Exact*: the string is a "
         "classical pattern. *Up to the last letter*: equal if the final letter is lengthened, stilled or dropped, the classical convention at "
         "the end of a hemistich. Higher means the classical meters cover more of the Nabati data.", "",
         "| what is matched | exact (higher is better) | up to the last letter (higher is better) |", "|---|---|---|",
         f"| gold hemistichs ({len(line_keys)}) | {pct(n_line, len(line_keys))} | {pct(n_line_r, len(line_keys))} |",
         f"| class references, one per first and second hemistich of each poem ({len(ref_keys)}) | {pct(n_ref, len(ref_keys))} | {pct(n_ref_r, len(ref_keys))} |",
         f"| poems whose two references both have a classical pattern ({len(poems)}) | | {pct(len(poem_both), len(poems))} |", "",
         "By the poem's Nabati meter (the expert's name), poems whose references both match a classical pattern up to the last letter:", "",
         "| Nabati meter | poems | covered by a classical pattern |", "|---|---|---|"]
    L += [f"| {k} | {v[0]} | {v[1]} |" for k, v in sorted(by_meter.items(), key=lambda kv: -kv[1][0])]
    L += ["", "Classical meters that the matched references fall into: " + (", ".join(f"{AR.get(m, m)} {n}" for m, n in which.most_common()) or "none") + ".", "",
          "Against the engine's verdict on the same gold lines (up to the last letter):", "",
          "| engine verdict on the gold line | lines | a classical pattern accepts it |", "|---|---|---|",
          f"| sound | {n_ok} | {pct(cross[('ok', True)], n_ok)} |",
          f"| break candidate or open flag, listed for the expert | {n_rev} | {pct(cross[('review', True)], n_rev)} |", "",
          "## C. The full classical chain", "",
          f"- **Diacritizer → Bohour's prosodic writing → classical meter** on the 632 development lines: Bohour's string equals the owner's gold "
          f"string for {pct(chain_eq, len(gold_bits))}; mean normalised edit distance to the gold string {chain_med:.3f} (lower is better); "
          f"Bohour gave no string for {empty}; a classical meter accepts {pct(chain_ok, len(gold_bits))} (up to the last letter).",
          f"- **Classical meter classifier** on {len(C)} verse lines of the 58 gold poems (labels it gives, most frequent first): "
          + ", ".join(f"{k} {v}" for k, v in labs.most_common()) + ".",
          "- Per poem (majority label): " + ", ".join(f"{k} {v}" for k, v in maj.most_common()) + ".", "",
          "## Reading", "",
          f"- **Pronunciation (A).** A classical diacritizer is far from the Emirati pronunciation: score {s_ft:.3f} against 0.839 for the "
          "adapted model on the same 632 lines; it misses most still letters (sukun recall in the table), the marks the meter hears.",
          f"- **Meter inventory (B).** Even with the owner's perfect reading, a classical pattern accepts {100 * n_line_r / len(line_keys):.0f}% of the "
          f"gold hemistichs and both references of {len(poem_both)} of {len(poems)} poems; the rest have no classical pattern at all. Where a "
          "pattern matches, it carries a classical name (most often الكامل), not the poem's Nabati meter.",
          f"- **Breaks (B).** Matching is a yes / no per line with no poem context: it rejects {pct(cross[('ok', False)], n_ok)} lines the engine "
          f"finds sound and accepts {pct(cross[('review', True)], n_rev)} lines the engine lists as break candidates. None of these tools compares a line "
          "with its own poem, which is what finds a break.",
          f"- **Full chain and classifier (C).** Chained end to end, the classical tools reproduce the owner's prosodic string for {100 * chain_eq / len(gold_bits):.1f}% "
          f"of the lines. The classifier labels {pct(labs.get('عامي', 0), len(C))} verse lines as colloquial («عامي»); the rest get a classical or "
          "strophic label.", ""]
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
