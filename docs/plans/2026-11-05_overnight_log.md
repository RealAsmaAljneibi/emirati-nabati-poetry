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
