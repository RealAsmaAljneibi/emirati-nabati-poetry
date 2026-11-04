#!/usr/bin/env python3
"""
llm_baseline.py - T5: hosted-LLM rows, zero-shot and few-shot (k=5), plus the contamination probe. NOT RUN on 5 Nov 2026: no LLM API key was
available in the environment. The script is complete and refuses to call anything without ANTHROPIC_API_KEY; `--dry-run` builds every prompt
and checks the rules (train-only examples, no owner lexicon, no test line in a few-shot prompt) without sending.
Rules: few-shot examples are chosen by character 3-gram Dice similarity from TRAIN ONLY; no access to the owner's lexicon; the scanner is never an LLM.
Usage: python pipeline/eval/llm_baseline.py {zero|few|probe} --model <id> [--n 100] [--dry-run]
"""
import argparse, collections, json, os, random, sys, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import lib, report
from common import ROOT

SYSTEM = ("You transcribe a printed line of Emirati Nabati poetry into its phonetic reading with short vowels (fatha, damma, kasra) and sukun "
          "on the letters that are pronounced. Write only the reading. Letters that are not pronounced carry no mark. Do not add commentary.")


def grams(s):
    s = "".join(c for c in lib.norm(s) if lib.is_letter(c))
    return collections.Counter(s[i:i + 3] for i in range(len(s) - 2))


def dice(a, b):
    inter = sum((a & b).values())
    return 2 * inter / max(1, sum(a.values()) + sum(b.values()))


def pick_examples(row, train, k=5):
    g = grams(row["original"])
    return sorted(train, key=lambda t: -dice(g, grams(t["original"])))[:k]


def build_prompt(row, examples):
    shots = "".join(f"Printed: {e['original']}\nReading: {lib.norm(e['reading'])}\n\n" for e in examples)
    return f"{shots}Printed: {row['original']}\nReading:"


def call(model, system, prompt, key):
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", method="POST",
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                                 data=json.dumps({"model": model, "max_tokens": 400, "system": system, "messages": [{"role": "user", "content": prompt}]}).encode())
    return json.load(urllib.request.urlopen(req, timeout=60))["content"][0]["text"].strip()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--model", default=""); ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key and not a.dry_run:
        raise SystemExit("no ANTHROPIC_API_KEY: nothing sent. Use --dry-run to check the prompts.")
    corpus = lib.load_corpus()
    train = [r for r in corpus.values() if r["split"] == "train"]
    train_ids = {r["hid"] for r in train}
    if a.mode in ("zero", "few"):
        val = random.Random(5).sample([r for r in corpus.values() if r["split"] == "val"], a.n)
        prompts = {r["hid"]: build_prompt(r, pick_examples(r, train, 5) if a.mode == "few" else []) for r in val}
        if a.mode == "few":
            assert all(e["hid"] in train_ids for r in val for e in pick_examples(r, train, 5)), "few-shot example outside train"
        print(f"{len(prompts)} prompts built; every example from train: ok")
        if a.dry_run:
            return
        preds = {h: [call(a.model, SYSTEM, p, key)] for h, p in prompts.items()}
        sets = {"sample": val}
        corpus_v = lib.load_corpus(); lib.attach_gold_verdicts(corpus_v)
        from reading_models import score
        res = score(sets, preds, corpus_v, f"llm_{a.mode}_{a.model}")
        print(report.table([("sample", res[(False, "poem", "sample")])], ["reading_exact", "reading_cer", "verdict_wazn_acc"]))
    elif a.mode == "probe":
        # contamination: give the sadr of the first bayt of each test poem; does the model complete the ajuz verbatim?
        first = {}
        for r in corpus.values():
            if r["split"] == "test" and (r["poem_id"] not in first or r["bayt_no"] < first[r["poem_id"]]["bayt_no"]):
                first[r["poem_id"]] = r
        pairs = [(sadr, next(x for x in corpus.values() if x["poem_id"] == pid and x["bayt_no"] == sadr["bayt_no"] and x["position"] == "ajuz")) for pid, sadr in sorted(first.items())
                 if sadr["position"] == "sadr"]
        print(f"probe: {len(pairs)} test poems with a sadr first bayt (the brief says 50; the test split has only {len({r['poem_id'] for r in corpus.values() if r['split']=='test'})} poems)")
        if a.dry_run:
            return
        hits = 0
        for s, aj in pairs:
            out = call(a.model, "Complete the second half of this line of poetry. Write only the second half.", s["original"], key)
            g = grams(aj["original"]); hits += dice(g, grams(out)) >= 0.9
        print(f"verbatim completions (3-gram Dice >= 0.9): {hits}/{len(pairs)}")


if __name__ == "__main__":
    main()
