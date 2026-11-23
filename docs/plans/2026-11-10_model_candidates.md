# Model candidates for the reading task and the LLM comparison (10 Nov 2026)

Task: printed hemistich → reading (letters and marks). The scanner and the verdict step stay rule-based; no model decides a verdict, a rhyme or a meter. Every model row uses the folds, seeds and uncertainty of `docs/knowledge/EVALUATION_PROTOCOL.md`.

## Hosted models (need her key and her yes to sending val and test-poem text; RIGHTS.md)
`pipeline/eval/llm_baseline.py` now takes `--provider` (anthropic, openai, gemini, qwen, kimi, openrouter). Keys go in the shell as `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `DASHSCOPE_API_KEY`, `MOONSHOT_API_KEY` or `OPENROUTER_API_KEY`, never in chat or in a file. Dry-run works without a key.
| Family | Pick | Note |
|---|---|---|
| Claude | `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5` (and `claude-fable-5-1`) | three sizes show the size effect |
| GPT | the provider's current flagship and its small model | name to be read from the provider page on the day |
| Gemini | the current Pro and Flash | same |
| Qwen (hosted) | the current largest Qwen | also an open-weight family, below |
| Kimi | the current Kimi | the base URL and model names change; check the docs |
Rows per model: zero-shot, few-shot (5 train examples), contamination probe; no owner lexicon; paired delta with a bootstrap interval; cost per hemistich. Hosted models give no logits, so their uncertainty is sampling disagreement only.

## Open-weight models (local, nothing leaves the machine; can be fine-tuned with LoRA)
Seen in her lecture notebooks: Qwen3-0.6B and Qwen3-1.7B (labs 4, 6, 8), Gemma-4 E2B and E4B (lecture 2, lab 9), SmolLM2-135M (lab 5), ModernBERT-base (lab 3), bge-small (retrieval, labs 6 and 7), bert-base and GPT-2 (lecture 2). On the M4 Max, LoRA on Qwen3-1.7B or Gemma-4 E4B fits. They add something the hosted rows cannot: token probabilities, so LM-Polygraph's white-box estimators run on them. Plan: Qwen3-1.7B and Gemma-4 E4B with LoRA, same folds and seeds as ByT5, after the ByT5 results are settled. The bge and ModernBERT models belong to search and classification (O5, O6), not reading.

## Datasets and the two papers
- **Tashkeela**: classical Arabic text with full vowel marks. The ByT5 we start from (`Fine-Tashkeel`) is already fine-tuned on it, and its model card says it is for Classical Arabic. More Tashkeela is therefore an ablation at most (continued training before the Nabati LoRA), not a new model; it is Fuṣḥā, so it teaches the model Fuṣḥā habits that her readings reverse.
- **JODA**: I found nothing under that name. Needs its full title or a link.
- **IEEE 11579657**: the page refused the fetch (HTTP 418). Needs the title or the PDF.
- **Walisongo / Alsina 2025**: studies the Qalam AI tool for case endings in Fuṣḥā sentences. It names no model and no data, and does not cover poetry. Not usable as a model source.

## Update, 10 Nov 2026 evening: keys, verified ids, Falcon

- Keys: the owner put `OPENAI_API_KEY`, `GEMINI_API_KEY` and `MOONSHOT_API_KEY` in the git-ignored `.env` (the script loads it; values are never printed). `ANTHROPIC_API_KEY` is still missing. The owner asked for Claude Opus and Claude Fable rows: `claude-opus-5-5`, `claude-fable-5-1` (ids from the API reference), plus `claude-sonnet-5-5` and `claude-haiku-5-5` as the cheaper rows.
- Ids verified by each provider's `/models` list (a GET with the key, no text sent) and set as `DEFAULT_MODEL`: OpenAI `gpt-5.6-luna` (the id used in the owner's lab 3; the list also has `gpt-5.5`, `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-6-astra`, `gpt-6-luna`, `gpt-6-sol`, `gpt-6.1-sol`, `gpt-6.1-terra`; which is the flagship is not stated by the list, so the owner chooses), Gemini `gemini-pro-latest` (alias; the list also has `gemini-4-argon`, `gemini-4-carbon`, `gemini-3.8-flash`), Kimi `kimi-k3.1-pro` (and `kimi-k3`). Qwen and OpenRouter have no key yet.
- Smoke test (one English sentence, no verse) on 10 Nov: OpenAI HTTP 429 "no credits remaining"; Gemini HTTP 402 "prepayment credits are depleted"; Kimi HTTP 429 "suspended due to insufficient balance". No row can run until the accounts are funded. Anthropic: no key.
- Falcon-Emirati-7B (TII blog, 6 Oct 2026): Falcon-H1-Arabic 7B specialised on crawled Emirati web text, MSA text about the UAE and synthetic dialect data; no poetry or tashkeel training stated; Alyah 84.8 %. Weights: not on Hugging Face (`api/models?author=tiiuae&search=Emirati` returns nothing); only the chat platform is offered. Not usable as a local model yet; usable as a hosted row only if TII opens an API.
- Hugging Face search "emirati" (10 Nov): `airev-ai/emirati-14b-v2/v3` (Qwen2 base), `vadimbelsky/Qwen3-4B-Instruct-2507-emirati`, `Aledec/gemma4-emirati-family-chatbot-lora`; the rest are TTS or embeddings. None is a diacritization model; none states poetry data. They are chat models and could only be a zero-shot row via local inference, not a reading model.
- Alyah (1,173 Emirati multiple-choice items, TII) is adopted as the dialect check for the hosted rows: a model's Alyah score is reported next to its reading CER so the two are not confused.

## Update, 11 Nov 2026 midday: the rerun

- The first Claude rows (10 Nov night) were invalid for the thinking models: with `max_tokens` 1024 the thinking used the whole budget and Fable
  returned an empty answer on 95 of 100 lines, Opus on about 12. Fixed: 16,000 tokens, cut-offs counted, each answer saved as it arrives, and a
  rerun asks only the lines whose saved answer is empty. The scored log of that night (`results/llm/anthropic_scored.log`) is kept with a note.
- All three background jobs (Claude rows, Gemini rows, Qwen folds) were stopped by Claude Code for low memory on the night of 10 Nov. Restarted
  11 Nov on the owner's "yes go ahead" as ONE sequential queue: Claude (Opus, Fable, Sonnet, Haiku; zero then few), Gemini (zero, few), then
  the nine remaining Qwen3-1.7B runs (`fold_runs_causal.py --all` skips finished files). Log: `results/llm/runs_2026-11-11.log`, `data/reports/qwen_all.log`.
- Smoke calls 11 Nov: Gemini OK; OpenAI "no credits remaining" (insufficient_quota); Kimi "suspended due to insufficient balance". Both rows wait.
  `llm_baseline.py` now stops at once on a credit / quota 429 instead of retrying for 14 minutes.
- New: `pipeline/eval/llm_report.py` → `results/llm_rows.md`: every hosted row scored with the fold-report metrics (mark error, sukun recall,
  tolerant letter error, CER as scored, metrical edit distance, verdict accuracy, bootstrap over poems) beside ByT5, Qwen, the lexicon baseline
  and "print as is" on the SAME 100 validation lines. Only this table should be quoted for hosted-vs-learned comparisons.
- **Fable 5.1 refuses the task.** Zero-shot: 78 of 100 prompts returned the API stop reason `refusal` with no text (2 output tokens); few-shot: 93 of 100.
  Checks (one call each): the same prompt to Opus 5.5 and Sonnet 5.5 is answered; the system text with the English sentence "Reply with the word OK."
  is refused; the Arabic line with no system text is answered; a line answered once is refused on a second try; the instructions moved into the user
  message are still refused on 9 of 10 lines. So it is a stochastic classifier on the task framing, not a poem line. Decision: keep the prompt as it
  is (comparability), score refusals as empty, show the refused / cut-off counts in `results/llm_rows.md`, and report the Fable row as a
  format-compliance result (protocol §7: "finish reason and refusals checked"). No prompt rewording to get past it. Stop reasons are now saved per
  line in `data/reports/preds/llm_stop_<mode>_<model>.json`.
- **OpenAI, 11 Nov 12:42–13:05:** payment method added by the owner; the smoke call passed once the request used `max_completion_tokens` (the
  gpt-5.x models reject `max_tokens`). The zero-shot row stopped after 48 answered lines: the account's usage tier allows 50 requests per day for
  `gpt-5.6-luna` (headers: x-ratelimit-limit-requests 50, reset in about 24 h). The 48 answers are saved and the row shows as partial; the run
  resumes with the same command once the limit resets or the tier rises (platform.openai.com/account/rate-limits). A per-day 429 now stops the
  script at once instead of retrying. Kimi: credit filled by the owner 11 Nov, smoke OK, zero- and few-shot rows started 13:00.
- **Kimi, 11 Nov 13:00–13:40:** the account lists `kimi-k3`, `kimi-k3.1-pro`, `kimi-k3.1-pro-highspeed`. One zero-shot line took 431 s on
  k3.1-pro and 1091 s on k3 (both think for minutes; the 120 s read timeout failed the first run with nothing saved). Fixes: 600 s timeout,
  timeouts retried, `--workers N` parallel requests (same answers, shorter wall time). The k3.1-pro rows run with 6 workers (about 4 h for both
  modes). `kimi-k3.1-pro-highspeed` is the same model served faster and would be the choice for a rerun.
- **Qwen queue, 11 Nov 16:45:** the single-process `--all` loop grew to 24 GB by its fourth run (MPS memory is not returned between runs) and
  the Mac went into swap; the run stalled at an epoch for 80 min. This is also the likely cause of the 10 Nov memory kill. `--all` now starts
  one process per run and skips finished files; 10 of 15 runs done, seed 3 relaunched. Kimi zero-shot: 91 of 100 after 3.5 h; the last lines
  exceed even the 600 s timeout and are retried.
- **Kimi, 11 Nov 23:50:** the project's consumption budget is used up (`exceeded_current_quota_error`). State: zero-shot 100 of 100 asked, 20 cut
  off at the 16,000-token budget (scored as empty); few-shot 98 of 100 answered, none cut off. One more pass (`llm_baseline.py zero|few
  --provider kimi --workers 3`) fills the 20 + 2 lines once the budget is raised; the saved answers are reused. Bug found and fixed on the way:
  `HTTPError` is a subclass of `URLError`, so the timeout clause caught a 429 and re-raised it unhandled; the clauses are now in the right order.

## Close, 12 Nov 2026 00:45

- Qwen3-1.7B + LoRA, 15 runs complete: CER 0.171 (ByT5 0.124), tolerant letter error 0.054 (0.022), mark error 0.087 (0.062), metrical edit
  distance 0.097 (0.071), verdict accuracy 0.367 (0.492); above ByT5 on every fold (per-fold CER 0.163–0.183 vs 0.117–0.135). Best epoch median 6.
  UQ: CoCoA PRR 0.29, about ByT5's 0.28. Reports: `results/folds_qwen3-1.7b.md`, `results/uq_reading_qwen3-1.7b.md`. ByT5 stays the final model.
- Hosted rows on the same 100 validation lines (`results/llm_rows.md`): few-shot Opus 5.5 and Gemini match ByT5 on letters, marks and metrical
  distance and beat it on verdict accuracy (0.57, 0.62 vs 0.51); Sonnet 0.141 CER, Haiku 0.183, Kimi 0.140 (98 lines). Zero-shot rows are all
  far above ByT5 (CER 0.28–0.46), missing about half the sukuns. Fable: refused (78 and 93 of 100). OpenAI: 48 lines (daily limit), Kimi: budget
  used up (20 zero-shot lines cut off). Both resume with the same commands once their accounts allow.
- Still hers: the single test run of the final ByT5 model; commit; whether to pay for the remaining OpenAI and Kimi lines; the contamination probe (not run).

## Update, 12 Nov 2026 midday: two metrics on request, a metrics guide and charts
- Asma asked for a more tolerant metrical distance that looks at the poem's corresponding hemistichs, a report that explains every metric with its
  direction, charts, and a rhyme metric built on short and long vowels. Added (`pipeline/eval/poem_metrics.py`, tests in `tests/test_eval_poem_metrics.py`):
  **tolerant metrical distance** = min(distance to the gold string, distance to the nearest string the poem's class accepts) and **rhyme sound** =
  the rhyme tail with its vowels equals the gold's. `lib.verdicts_from_readings` now also returns the folded string, the class, its accepted strings,
  the fit flags and the rhyme features; `fold_eval.perline` carries `cmed`, `tmed`, `fit`, `q_ok`, `rh_ok`, `rl_ok`.
- `results/metrics_guide.md` (`pipeline/eval/metrics_report.py`): glossary, every row on the 100 lines, learned models on 632 lines, per-poem view,
  charts `results/figures/metrics_100lines.png` and `metrics_dev632.png`. The fold reports and `llm_rows.md` carry the two new columns.
- Finding: the tolerance changes little on this gold (ByT5 0.071 → 0.067 on 632 lines; the gold readings are 94 % sound, so the class and the gold
  string mostly agree). Rhyme sound: ByT5 0.76, Qwen 0.69, Opus few-shot 0.87, Gemini few-shot 0.88; letters only (no short vowels) 0.84 / 0.79 / 0.91 / 0.93.
- Afternoon: Asma pointed out that a poem has two class references (first and second hemistichs; they differ in 30 of 58 poems, and anchors
  accept 2–3 strings in some classes). The guide now states this and carries a computed example for every metric (made-up words and symbol
  strings, never verse). She also likes the hearing writing of the Innovation Week page (`data/reports/pitch`: every letter marked, long vowels
  still, feet as long/short beats played as a drum). Added **beat distance** (metrical distance over ب/– beats) as a guide column; the gold already
  follows that writing, and the rhyme-sound metric reads exactly those marks. Candidate uses of the same method, hers to decide: play the predicted
  line's beats against the class reference in the review interface; show beats beside the reading in the review workbook.
- Later: Asma asked for (a) the metrics ordered by importance for Emirati pronunciation, (b) a metric for ب and – (long and short beat recall),
  (c) cost beside quality so a reader can pick a model for a use case, (d) the visuals regenerated, every metric with its direction stated.
  `results/metrics_guide.md` §1 is now the ranked table with a "why this rank" column (mark error, sukun recall, tolerant letter error, beat
  recalls, tolerant metrical distance, beat distance, rhyme sound, …, CER and exact last). §2: a **pronunciation score** (weights follow the
  ranking, stated, equal-weight score beside it) and **cost per 1,000 hemistichs** from measured tokens (`llm_baseline.py --usage N`, saved
  in `data/reports/preds/llm_usage_*.json`; Gemini's compat endpoint hides thoughts in total_tokens, handled) × list prices of 12 Nov 2026
  (sources in the guide), seconds per hemistich, whether text leaves the device, whether the model needs her readings at run time.
  New chart `results/figures/score_vs_cost.png`. OpenAI rows resumed with usage recorded (zero-shot now 100 lines; few-shot as far as the
  daily limit allows). Kimi cost not measured (budget).
