# Overnight log, 5 Nov 2026

Unattended run. Hard rules from the brief are followed; conservative option taken at every decision.

## Environment (start)
- macOS, no GPU (no `nvidia-smi`), `.venv` had only openpyxl; no sklearn, torch, transformers or peft. Only API key in the environment: a search key (no LLM key).

## T1 gold audit: done
- Rule, per-poem counts and the frozen subset: `docs/plans/gold_audit_2026-11-05.md`. 541 of 1,328 clean (train 122 / val 135 / test 284).
- **Finding:** the brief says 91 excluded lines; the data gives 787. 91 = 632 − 541, a mix of two different bases. Reported as is.
- `data/splits/` is git-ignored with the rest of `data/`; the sha256 of the list is in the audit so the freeze is checkable.

## T2 evaluation harness: done (pipeline/eval/)
- `lib.py` (metrics, poem-level bootstrap 1000x, verdict-from-reading, Expert Rules post-filter), `report.py` (tables), `gold_audit.py`, `gold_validity.py`, `crf_baseline.py`.
- Sets: full val (316), poet-disjoint val (102 lines; val poems whose poet has no train poem, same poet_key rule as `poet_disjoint_slice.py`), clean val (135). OOV (word types not in train) is reported with every result: **~61 % of val tokens are OOV, and 99 % of val lines have at least one OOV word**. Read every number with that in mind.
- Single-bayt mode: implemented for verdicts (`scope="bayt"`: each bayt scanned alone against the poem's gold class reference) and for context-using readers.
- Ceilings checked: gold reading through the harness reproduces the stored verdict 316/316 (wazn, qāfiya) in poem scope; in single-bayt scope wazn 316/316 and qāfiya 308/316 (a bayt alone has too little rhyme evidence). So differences below come from the model, not the harness.
- **Finding (important):** letter-state labels over *printed* letters are a lossy view of the reading. `letters.jsonl` labels a printed letter `silent` also when the alignment finds no match, and the reading has sounds that the print lacks. Realising the **gold** states as a reading gives the gold wazn verdict on only 125 of 316 val lines. So a states-only model cannot be scored on verdicts; verdict accuracy is reported only for reading-level models. State labels are silver by construction.
- Gold validity (`results/gold_validity.md`): 22 of 1,328 gold lines carry an R1/R2/F1 flag (R1 17, R2 10, F1 1; train 1, val 2, test 19). Listed by id, not changed.

## T3 CRF baseline: done (`results/crf_letter_states.md`)
- Spec features; whole-word variant gives no gain. Learning curve on full val, state accuracy: 100 lines 0.886, 200 0.894, 300 0.901, all 316 0.902 (3 seeds for subsets). Chosen on val: c1 0.3, c2 0.1, spec features. Final val: accuracy 0.906 [0.854, 0.934], macro-F1 over silent/sakin/moving 0.877.
- Post-filter (R1/R2/F1 constrained decoding): accuracy 0.910 with it vs 0.906 without. Decoding on printed letters only is approximate (see finding above); 139 of 316 unconstrained predictions carried a flag and 0 do after decoding.
- `doubled` occurs once in val; excluded from macro-F1.

## Downloads and installs (rule 5)
- PyPI: numpy, scikit-learn, sklearn-crfsuite (T3); torch, transformers, peft, accelerate, sentencepiece (T4).
- Hugging Face Hub: `basharalrfooh/Fine-Tashkeel` (pytorch_model.bin 2.9 GB, config, tokenizer files) into `data/models/fine_tashkeel/` (git-ignored). d_model 1536, 24 layers: ByT5-base size, not small.

## T4 reading model: done (`results/reading_models.md`)
- Base: `basharalrfooh/Fine-Tashkeel` (ByT5-base size, 580 M parameters; the specified checkpoint downloaded fine, no fallback). LoRA on q/k/v/o, trained on MPS (Apple GPU; no CUDA), 2.7 M (r8) / 5.3 M (r16) trainable parameters.
- Selection on val (CER, full val): r8/12 ep 0.1446, r16/12 ep 0.1392, r8/25 ep 0.1344, **r16/25 ep 0.1324 (chosen)**.
- Val, chosen model: reading CER 0.132 [0.119, 0.145], exact match 0.032, letter-state accuracy 0.942 (CRF: 0.906), wazn verdict accuracy 0.478, with the post-filter 0.503. Learning curve CER: 100 lines 0.158, 200 0.148, 300 0.138, all 0.132 (one subset per size).
- Lexicon baseline: CER 0.441, exact 0.000 (61 % of val tokens are OOV and OOV words are copied unmarked).
- **Read this before quoting verdict numbers:** the always-سليم answer scores 0.937 on val wazn accuracy, so the ByT5 verdict accuracy (0.48-0.50) is *worse* than a constant. The predicted readings are close in characters (CER 0.13) but only 3-4 % match exactly, and most of them no longer scan as the gold template. Spelling is learned; the metre-relevant marks are the weak part. The broken-line recall is high (0.85) only because most predictions look broken. Honest summary: at 316 training lines the reading model does not yet support the verdict step.
- The post-filter (first beam candidate with no R1/R2/F1 flag) lifts verdict accuracy by about 2.5 points on val and 3.6 on test; CER unchanged.
- Predicted readings and states are cached in `data/reports/preds/` (git-ignored; contain verse).

## T5 hosted-LLM rows: NOT RUN
- No LLM API key in the environment (only a search key). I did not fake or substitute anything. `pipeline/eval/llm_baseline.py` is complete (zero-shot, few-shot k=5 by character 3-gram Dice from train only, contamination probe); `--dry-run` confirmed 100 prompts built, every few-shot example from train, no test line in a prompt. Run needs `ANTHROPIC_API_KEY` and your go-ahead (book text goes to a hosted service).
- The brief says 50 test poems for the probe; the test split has **29** poems. The probe uses all 29.

## T6 error injection: done (`results/error_injection.md`)
- 296 val lines the scanner calls سليم, one variant per error type. Recall: swap_harakah 0.642 (0.984 on the 193 swaps that change the Khalīlī string), drop_letter 0.767, swap_word 0.806; pooled R 0.738, P 1.000 (controls are سليم by construction, so P is trivial), F1 0.849.
- Real flagged val lines: the scanner flags 20 of 20, by construction (same scanner). Not independent evidence.
- Variants written to `data/ds03/tables/injected_errors.jsonl` (was empty; derived table, git-ignored).

## T8 final test evaluation (one run per model; `results/test_final.md`)
- Run once each: feature CRF, lexicon lookup, ByT5 + LoRA r16 (retrained on train with the val-chosen config). No tuning on test. Any further model needs its own single run; re-running a changed config on test would count as tuning.
- Test (696 lines; 694 scored, MIT-0107 bayt 1 is excluded from the scan): ByT5 CER 0.128, state acc 0.938, wazn verdict acc 0.401 (0.437 with post-filter); clean 284 lines: CER 0.116, wazn 0.459 (0.505). Without the two weak poems the numbers are in the file. Feature CRF state acc 0.897. Lexicon CER 0.443. Always-سليم reference is printed in the file.
- OOV on test: 65 % of tokens, 99.7 % of lines have an OOV word.
- Minor: reading and state metrics are computed on the 694 lines that also receive a verdict, not on 696.
- Requirements updated; `make eval-quick` (audit, validity, CRF, injection, lexicon, report) reproduces its tables and was run; `make eval` adds the ByT5 runs (retraining on MPS is not bit-reproducible, expect small drift).
- Tests: 186 passed, 1 skipped.

## T7 paper outline: done (`docs/plans/paper_outline.md`)
- Related-work paragraph is written from what I know of those papers and the ones in `docs/papers/`; Sadeed/SadeedDiac-25, CATT, NADI 2025, Ashaar, SaudiBERT/AraRoBERTa and the earlier meter-classification papers were **not re-read**, so every citation and the "gap" claim must be verified before use.

## Decisions for you tomorrow
1. **The "91 excluded lines".** The data gives 787 excluded of 1,328 (541 kept). Which subset did you mean? 91 = 632 − 541 mixes two bases.
2. **Clean-subset rule.** Keep "last change involved no template" (541), or tighten it? `owner-corrected` lines were reviewed with scan columns available.
3. **Hosted LLM rows.** Give me a key and the model list, and confirm sending val-sample and test-poem text to a hosted service (RIGHTS.md). The probe covers 29 poems, not 50.
4. **Verdict step.** Reading CER is fine but verdicts are worse than "always سليم". Options: more training lines (the learning curve is still falling), rank beam candidates by engine fit (puts the rule-based scanner into decoding; it would shape predictions toward the templates, so it needs your ruling), or report the reading task and the verdict task separately. I did none of these.
5. **Letter-state labels are silver.** Hand-check a sample, or drop letter-state F1 from the headline?
6. **Fine-Tashkeel is ByT5-base size**, not small. Fine for the capstone on this machine; say if you want a small model as an ablation.
7. **`data/splits/clean_eval_subset.txt` is git-ignored** with the rest of `data/`; its sha256 is in the audit. Commit the id list (ids only, no text) if you want it versioned.
8. **22 gold lines carry R1/R2/F1 flags** (train 1, val 2, test 19; ids in `results/gold_validity.md`). Unchanged; for you and Bu Nasser.
9. **Related-work citations** need checking (see T7).
