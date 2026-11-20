# ADR-0008: Evaluation protocol — poem-level folds, seeds and uncertainty quantification

Date: 2026-11-10
Status: Accepted (owner, 10 Nov 2026)

## Context
The models of 5 Nov (feature CRF, ByT5 + LoRA, lexicon baseline) were selected on one fixed val set of 316 lines, trained with one
seed and a fixed number of epochs, and the learning curve had one draw per size. Retraining on the Mac is not bit-reproducible, so a
difference between two configurations could be noise. The gold has changed since (54 lines), and the project promises abstention and
a selective-accuracy curve. Asma asked on 10 Nov whether folds and seeds would "increase the number of data" and asked that
uncertainty quantification be included and that the methodology be documented.

## Decision
`docs/knowledge/EVALUATION_PROTOCOL.md` is the one place for the evaluation method. In short:
- the development pool (train + val, 29 poems, 632 lines) is cut once into 5 poem-level folds; test is never in a fold;
- every configuration runs with 3 seeds; tables show mean, min–max and a bootstrap interval labelled "sampling noise only";
- the chosen configuration is trained on all development lines and scored on test once per seed, in one table produced once;
- uncertainty is a per-line score (higher = more likely wrong) evaluated by prediction–rejection ratio and by isotonic calibration
  with Brier score and reliability diagram; the abstention threshold is set on calibrated confidence on the folds;
- the course items adopted are listed by number in the protocol; agreement statistics, masked infilling and anything that generates
  verse are excluded.

Folds and seeds do not add data. Data grows only through the owner's readings; silver drafts may be added to training as a marked
ablation and never become gold.

## Addendum (10 Nov 2026, evening)
- Each task has its own headline metric (protocol §4.1): chosen for the shape of its errors, not for convenience.
- The uncertainty metrics follow LM-Polygraph's `ue_metrics` (PRR, risk–coverage AUC, ECE, isotonic calibration). The package is
  cloned for reference (`third_party/`, git-ignored) and not installed; `pipeline/eval/metrics.py` implements the definitions and is
  tested. Installing the package to cross-check the numbers is a later, optional step.
- Early stopping uses the held-out fold (as written above), which makes the fold CER slightly optimistic. Therefore the final model
  is trained for the median best epoch over the folds as a fixed epoch count, never stopped on test.

## Consequences
- More machine time (about 27 ByT5 runs instead of 7) and a small harness extension (`folds.py`, `uq.py`, fold and seed arguments).
- Numbers from 5 Nov remain as "on the 5 Nov gold, one seed"; the course report quotes the new protocol's tables.
- The interface's "review" tier gets a defined meaning: the model abstains below a calibrated confidence threshold; it never edits a
  reading (rule zero) and never changes an engine verdict.
- No change to rights or data handling; the test split stays unseen during tuning; the LLM baseline keeps its separation.
