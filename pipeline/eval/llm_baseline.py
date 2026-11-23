#!/usr/bin/env python3
"""
llm_baseline.py - T5: hosted-LLM rows, zero-shot and few-shot (k=5), plus the contamination probe. Keys come from the shell environment or the
git-ignored `.env` at the repo root (10 Nov 2026: the owner put OPENAI_API_KEY, GEMINI_API_KEY, MOONSHOT_API_KEY there); nothing is sent without
a key, and `--dry-run` builds every prompt and checks the rules (train-only examples, no owner lexicon, no test line in a few-shot prompt) without sending.
`smoke` sends one short English sentence (no verse) to check the endpoint and the parameter names before a real run.
Rules: few-shot examples are chosen by character 3-gram Dice similarity from TRAIN ONLY; no access to the owner's lexicon; the scanner is never an LLM.
Model ids were read from each provider's /models list on 10 Nov 2026 (DEFAULT_MODEL); the Claude ids come from the API reference.
Usage: python pipeline/eval/llm_baseline.py {zero|few|probe|smoke} --provider {anthropic|openai|gemini|qwen|kimi|openrouter} [--model <id>] [--n 100] [--dry-run]
"""
import argparse, collections, json, os, random, sys, time, urllib.error, urllib.request, concurrent.futures, threading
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


PROVIDERS = {   # name -> (base URL of an OpenAI-compatible chat endpoint or None for the Anthropic API, environment variable of the key); check each provider's docs before use
    "anthropic": (None, "ANTHROPIC_API_KEY"),
    "openai": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY"),
    "qwen": ("https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions", "DASHSCOPE_API_KEY"),
    "kimi": ("https://api.moonshot.ai/v1/chat/completions", "MOONSHOT_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY"),   # one key for many open-weight models
}
PROVIDER = ["anthropic"]
DEFAULT_MODEL = {"anthropic": "claude-opus-5-5", "openai": "gpt-5.6-luna", "gemini": "gemini-pro-latest", "kimi": "kimi-k3.1-pro", "qwen": "", "openrouter": ""}
CLAUDE_ROWS = ["claude-opus-5-5", "claude-fable-5-1", "claude-sonnet-5-5", "claude-haiku-5-5"]   # the owner asked for Opus and Fable (10 Nov 2026)
REFUSED = [0]
STOPPED = [0]
STOP = [""]                      # stop / finish reason of the last call, saved per line beside the raw answers (protocol §7: finish reason and refusals checked)
LOCK = threading.Lock()


def load_env():
    """read KEY=value lines of the repo-root .env into the environment when the variable is not already set; values are never printed"""
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def call(model, system, prompt, key):
    """-> answer text; the stop reason is left in STOP[0] (for the single-threaded smoke and probe modes)"""
    text, STOP[0], _ = ask(model, system, prompt, key)
    return text


def _usage(u, t0):
    """provider usage dict -> {"in", "out", "reasoning", "s"}: tokens billed as input and as output (reasoning included in out where the provider counts it so), wall seconds"""
    u = u or {}
    det = u.get("completion_tokens_details") or {}
    i, o = u.get("input_tokens", u.get("prompt_tokens")), u.get("output_tokens", u.get("completion_tokens"))
    hidden = max(0, (u.get("total_tokens") or 0) - (i or 0) - (o or 0)) if i is not None and o is not None else 0   # Gemini's compat endpoint: thoughts are in total_tokens only (12 Nov: 34 + 3 of a total 400); they are billed as output
    return {"in": i, "out": None if o is None else o + hidden, "reasoning": det.get("reasoning_tokens") or (hidden or None), "s": round(time.time() - t0, 2), "raw": u}


def ask(model, system, prompt, key):
    """-> (answer text, stop / finish reason, usage); safe to run in several threads (--workers). Usage (12 Nov 2026) feeds the cost per hemistich in results/metrics_guide.md."""
    url = PROVIDERS[PROVIDER[0]][0]
    t0 = time.time()
    if url:
        req = urllib.request.Request(url, method="POST", headers={"Authorization": f"Bearer {key}", "content-type": "application/json"},
                                     data=json.dumps({"model": model, ("max_completion_tokens" if PROVIDER[0] == "openai" else "max_tokens"): 32000,   # OpenAI's reasoning models reject max_tokens; reasoning counts against the budget (Kimi k3.1 emptied 16000 on 4 of 20 lines, 11 Nov)
                                                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}).encode())
        for attempt in range(8):                                   # 429 / 5xx: wait and retry (the Anthropic SDK does this itself)
            try:
                body_j = json.load(urllib.request.urlopen(req, timeout=600))     # Kimi k3.1 thinks for minutes on one line: 120 s timed out (11 Nov)
                ch = body_j["choices"][0]
                return (ch["message"].get("content") or "").strip(), ch.get("finish_reason", ""), _usage(body_j.get("usage"), t0)
            except urllib.error.HTTPError as e:                  # before URLError: HTTPError is a subclass of it (a 429 escaped unhandled on 11 Nov and ended the Kimi few-shot run at 98 of 100)
                body = e.read()[:300]
                credit = any(w in body.lower() for w in (b"insufficient_quota", b"credit", b"balance", b"suspended", b"billing", b"per day", b"rpd"))
                if e.code in (429, 500, 502, 503) and attempt < 7 and not credit:   # a quota / credit / per-day 429 is not transient: stop at once (the saved answers are kept for a later resume)
                    wait = 30 * (attempt + 1); print(f"{PROVIDER[0]} HTTP {e.code}; waiting {wait}s", flush=True); time.sleep(wait); continue
                raise SystemExit(f"{PROVIDER[0]} {model}: HTTP {e.code} {body!r}")
            except (TimeoutError, urllib.error.URLError) as e:
                if attempt < 7:
                    print(f"{PROVIDER[0]} {type(e).__name__}: {e}; retrying", flush=True); time.sleep(10); continue
                raise SystemExit(f"{PROVIDER[0]} {model}: {e}")
    import anthropic                                       # thinking is left at the model's default (adaptive); no fallback model, so a row is one model only
    r = anthropic.Anthropic(api_key=key).messages.create(model=model, max_tokens=16000, system=system, messages=[{"role": "user", "content": prompt}])
    usage = {"in": r.usage.input_tokens, "out": r.usage.output_tokens, "reasoning": None, "s": round(time.time() - t0, 2)}   # output_tokens include the thinking
    if r.stop_reason == "refusal":                           # 11 Nov: Fable 5.1 refused 78 (zero-shot) and 93 (few-shot) of 100 lines; Opus and Sonnet answer the same prompts.
                                                             # The refusal also fires on the system text with an English sentence, so it is the task framing, not a line. Reported, not worked around.
        with LOCK: REFUSED[0] += 1
        return "", "refusal", usage
    if r.stop_reason == "max_tokens":                        # 10 Nov: with max_tokens 1024 the thinking used the whole budget and 95 of 100 Fable answers were empty
        with LOCK: STOPPED[0] += 1
    return "".join(b.text for b in r.content if b.type == "text").strip(), r.stop_reason, usage


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--model", default=""); ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--provider", default="anthropic", choices=sorted(PROVIDERS))
    ap.add_argument("--workers", type=int, default=1, help="parallel requests (the answers are the same; only the wall time changes)")
    ap.add_argument("--usage", type=int, default=0, metavar="N", help="cost probe: re-ask the first N sample lines one at a time, save tokens and seconds per line, keep the saved answers as they are"); a = ap.parse_args()
    PROVIDER[0] = a.provider
    load_env()
    a.model = a.model or DEFAULT_MODEL[a.provider]
    key = os.environ.get(PROVIDERS[a.provider][1])
    if not key and not a.dry_run:
        raise SystemExit(f"no {PROVIDERS[a.provider][1]}: nothing sent. Use --dry-run to check the prompts.")
    if a.mode == "smoke":
        print(a.provider, a.model, "->", call(a.model, "Answer in one word.", "Reply with the word OK.", key)[:40])
        return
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
        from reading_models import score, PREDS
        os.makedirs(PREDS, exist_ok=True)
        raw = os.path.join(PREDS, f"llm_raw_{a.mode}_{a.model}.json")        # every hosted answer is saved as it arrives, so a scoring error never loses paid calls
        preds = json.load(open(raw, encoding="utf-8")) if os.path.exists(raw) else {}
        stop_path = raw.replace("llm_raw_", "llm_stop_")
        stops = json.load(open(stop_path, encoding="utf-8")) if os.path.exists(stop_path) else {}
        usage_path = raw.replace("llm_raw_", "llm_usage_")                    # tokens and seconds per line (12 Nov 2026): the cost rows of results/metrics_guide.md
        usage = json.load(open(usage_path, encoding="utf-8")) if os.path.exists(usage_path) else {}
        if a.usage:                                                             # cost probe only: one request at a time so the seconds are a latency, answers untouched
            for h in list(prompts)[:a.usage]:
                _, _, usage[h] = ask(a.model, SYSTEM, prompts[h], key)
                json.dump(usage, open(usage_path, "w"))
                print(h, usage[h], flush=True)
            return
        pending = [(h, p) for h, p in prompts.items() if not preds.get(h, [""])[0]]        # missing or empty: ask again
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:          # --workers > 1 for slow thinking models (Kimi k3.1: about 7 min per line)
            futs = {ex.submit(ask, a.model, SYSTEM, p, key): h for h, p in pending}
            for f in concurrent.futures.as_completed(futs):
                h = futs[f]; preds[h], stops[h], usage[h] = [f.result()[0]], f.result()[1], f.result()[2]
                json.dump(preds, open(raw, "w"), ensure_ascii=False); json.dump(stops, open(stop_path, "w")); json.dump(usage, open(usage_path, "w"))
        corpus_v = lib.load_corpus(); lib.attach_gold_verdicts(corpus_v)
        sets = {"sample": [corpus_v[r["hid"]] for r in val]}                  # rows with gold verdicts (the sample was drawn from the plain corpus)
        res = score(sets, preds, corpus_v, f"llm_{a.mode}_{a.model}")
        empty = sum(1 for v in preds.values() if not v[0])
        if REFUSED[0] or STOPPED[0] or empty: print(f"refused: {REFUSED[0]}; cut off at max_tokens: {STOPPED[0]}; empty answers scored as empty: {empty}")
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
