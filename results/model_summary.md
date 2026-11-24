# Reading models: one-page summary (12 Nov 2026)

Task: printed line in → phonetic reading out (short vowels, sukun, the article and the few letter changes the owner makes). Gold = the owner's
readings. No line of verse is reproduced here; lines are referred to by id. Full tables: `results/folds_byt5.md`, `results/folds_qwen3-1.7b.md`,
`results/llm_rows.md`, `results/uq_reading.md`, `results/uq_reading_qwen3-1.7b.md`. Protocol: `docs/knowledge/EVALUATION_PROTOCOL.md`.

## Which models, and what they were trained on

| Model | Kind | Trained on the owner's readings? | What it sees at inference |
|---|---|---|---|
| ByT5 (Fine-Tashkeel) + LoRA r16 | encoder–decoder (seq2seq), byte level; 720M parameters (24 encoder and 6 decoder layers), 5.3M trained (0.74%) | yes: 5 poem folds × 3 seeds, 632 development lines | the printed line |
| Qwen3-1.7B + LoRA r16 | decoder-only (causal), reading as continuation | yes: same folds and seeds | the printed line as a prompt |
| Claude Opus 5.5 / Sonnet 5.5 / Haiku 5.5, Gemini (`gemini-pro-latest`), GPT (`gpt-5.6-luna`), Kimi k3.1-pro | decoder-only hosted LLMs | **no** (never fine-tuned) | zero-shot: the instruction and the line; few-shot: plus 5 train lines with their readings, chosen by character 3-gram similarity |
| Claude Fable 5.1 | decoder-only hosted LLM | no | refused the task on most lines (API stop reason `refusal`); its row is a format result |
| CRF (letter states) | sequence labeller, one tag per letter | yes | the printed line; it gives letter states, not a reading |
| Lexicon baseline | lookup of train readings by word | yes (train words only) | the printed line |

The hosted models never see the owner lexicon or any test line. Their answers are drafts that are scored, never gold.

## Results on the same 100 validation lines (`results/llm_rows.md`)

CER = character error rate as scored; tolerant letter error forgives what leaves the Khalīlī string unchanged; mark error counts vowel and
sukun marks; verdict acc = the engine's verdict on the predicted reading equals its verdict on the gold reading.

| Row | CER | tolerant letter err | mark err | metrical edit dist | verdict acc |
|---|---|---|---|---|---|
| ByT5 (3 seeds, out-of-fold) | 0.129 | 0.016 | 0.066 | 0.072 | 0.51 |
| Opus few-shot | 0.118 | 0.017 | 0.051 | 0.064 | 0.57 |
| Gemini few-shot | 0.141 | 0.019 | 0.047 | 0.063 | 0.62 |
| Sonnet few-shot | 0.141 | 0.014 | 0.073 | 0.089 | 0.37 |
| Kimi few-shot (98 lines) | 0.140 | 0.017 | 0.069 | 0.076 | 0.39 |
| Haiku few-shot | 0.183 | 0.026 | 0.096 | 0.095 | 0.29 |
| Qwen3-1.7B (3 seeds, out-of-fold) | 0.171 | 0.049 | 0.092 | 0.106 | 0.36 |
| Opus zero-shot | 0.281 | 0.038 | 0.209 | 0.101 | 0.23 |
| Sonnet zero-shot | 0.312 | | | | |
| GPT zero-shot (48 lines, daily limit) | 0.314 | | | | |
| Haiku zero-shot | 0.318 | | | | |
| Gemini zero-shot | 0.454 | | | | |
| Kimi zero-shot (20 cut off) | 0.460 | | | | |
| Lexicon baseline | 0.433 | | | | |
| Print as is (no model) | 0.520 | | | | |

Fable: 78 of 100 (zero) and 93 of 100 (few) refused. GPT few-shot and the missing GPT / Kimi lines wait for the daily limit and the budget.

## Full development pool, 632 lines (ByT5 vs Qwen)

| Model | CER | tolerant letter err | mark err | sukun recall | metrical edit dist | verdict acc | MCC |
|---|---|---|---|---|---|---|---|
| ByT5 + LoRA | 0.124 | 0.022 | 0.062 | 0.906 | 0.071 | 0.492 | 0.15 |
| Qwen3-1.7B + LoRA | 0.171 | 0.054 | 0.087 | 0.872 | 0.097 | 0.367 | 0.10 |

ByT5 is better on every metric and in every fold. Seed spread under 0.01 for both. Intervals in the fold reports are bootstrap over poems,
sampling noise only.

## The best model

- **Final model: ByT5 (Fine-Tashkeel) + LoRA, 12 fixed epochs** (`results/folds_byt5.md`). It is the best learned model, runs on the owner's machine,
  costs nothing per line, sends no text to a hosted service, and is measured on all 632 development lines.
- **Best hosted row: Opus few-shot.** On the same 100 lines it ties ByT5 on letters and marks (CER 0.118 vs 0.129, within noise) and beats it
  on verdict accuracy (0.57 vs 0.51); Gemini few-shot has the best verdict accuracy (0.62). These rows depend on the owner's 5 example
  readings per line: zero-shot, the same models are two to four times worse. So the signal is her readings, not the model's general Arabic.
- Hosted rows are 100 lines, not 632, so their intervals are wider; none is a candidate for the engine (no LLM in the engine).
- Every model's verdict accuracy is far below the constant "always sound" (0.94), the known weakness (M1, M3): the reading is close in
  letters but one moved sukun changes the engine's verdict.

## What else might reach the top (not run; each needs a prediction in the experiment log first)

1. **More owner readings.** The learning curve (M2) is still falling at "all" lines (0.151 → 0.140 → 0.134 → 0.124 for 100 / 200 / 300 / all).
   Data is the biggest lever and it grows only through her readings.
2. **Tagging instead of generation.** Most of the task is a label per letter (mark, sukun, keep / drop / double, article lam). A per-letter
   classifier over a pretrained Arabic encoder (or the ByT5 encoder alone) cannot drop or invent letters, so its letter error is bounded;
   the CRF already does letter states well. The reading would be rebuilt from the tags by the deterministic step. Likely to cut tolerant letter
   error, unclear on marks.
3. **Engine-ranked decoding.** Keep ByT5, decode 4 beams or 5 samples, pick the one the engine scans as sound. The oracle in `results/uq_reading.md`
   gives the headroom (verdict right for at least one of 5 samples 0.64 vs 0.49 for the top beam). The engine stays an LLM-free scanner; the choice
   among drafts is new behaviour and needs the owner's ruling.
4. **A larger ByT5** (ByT5-large, 1.2B) with the same LoRA recipe: same architecture that won, more capacity; slower per epoch on this machine.
5. **Hosted few-shot as a drafting aid for review**, never as gold and never in the engine; Opus few-shot drafts would be about as good as ByT5's
   and cost a hosted call per line. Training on hosted drafts is excluded (model drafts are never gold).
6. Not promising: a bigger decoder-only model fine-tuned the same way (Qwen 1.7B lost to the 720M ByT5 on every fold); a zero-shot hosted model.
