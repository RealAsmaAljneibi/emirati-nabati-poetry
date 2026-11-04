# November plan: letter-state tagger, baselines and evaluation (DS03)

Decision and reasons: `docs/decisions/0006-ds03-gold-allocation.md`. Data: `data/ds03/` (git-ignored).

## Models (letter-state tagger: raw book line → Emirati reading → letter states)
- **Character BiLSTM-CRF** and **ByT5-small**, trained on train gold; silver (scan-filtered LLM drafts) added as an ablation.
- Tuned on val gold only. Scored once on test gold, which is never looked at while tuning.

## Baselines (scored with the same scripts as the models)
- **Rules only:** the reading must be supplied (so it scores the scanner, not the reading step).
- **General LLM, zero- and few-shot:** raw line in, reading out. Test lines are never used as few-shot examples.

## Learning curve
Train on 100, 200 and 300 gold lines (nested subsets, fixed seed) and score on val; the report shows whether more data helps.

## End-to-end score
Raw book line → predicted reading → scanner (`src/emirati_poetry/wazn/`, DS03-v3) → verdict, against the gold verdicts. Report the
reading step and the verdict step separately, so an error can be placed.

## Metrics and rules
- Letter-state accuracy and macro-F1 (4 states), edit distance of the reading, verdict agreement; 95% bootstrap intervals,
  per-poet slices (Zayed, Bin Mitrif, Bin Tannaf).
- Splits are DS01's, poem-level. Every reading is an unconfirmed draft until the owner confirms it; only confirmed readings
  are training data (ADR-0005, decision 8).
- No model writes verse into any dataset.

## Added 4 Nov 2026 (after the DS03 freeze)
- Train/val/test = 316 / 316 / 696 confirmed hemistichs. The 2 weak poems (ZAY-0149, TAN-0045) are in test: show test results with and without them.
- 787 of the 1,328 readings were adjusted toward a template (`marks_source`), 541 were not. Report every reading-step and verdict-step result on all 1,328 and on the 541.
- Unchanged: no tuning on test; the LLM baseline never sees the owner's lexicon or examples.
