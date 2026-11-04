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
Raw book line → predicted reading → scanner (`scan.py`, `pattern.py`) → verdict, against the gold verdicts. Report the
reading step and the verdict step separately, so an error can be placed.

## Metrics and rules
- Letter-state accuracy and macro-F1 (4 states), edit distance of the reading, verdict agreement; 95% bootstrap intervals,
  per-poet slices (Zayed, Bin Mitrif, Bin Tannaf).
- Splits are DS01's, poem-level. Every reading is an unconfirmed draft until the owner confirms it; only confirmed readings
  are training data (ADR-0005, decision 8).
- No model writes verse into any dataset.
