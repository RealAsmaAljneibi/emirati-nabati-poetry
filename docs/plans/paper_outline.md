# Paper outline (draft, 5 Nov 2026)

Working title: *Pronunciation-first scansion of Emirati Nabati verse: an expert-rules engine, a phonetic gold set and a benchmark.*

## Contributions
1. **Dataset.** DS03: 58 Emirati Nabati poems, 1,328 hemistichs, each with an expert-supervised phonetic reading (letters, short vowels, sukun) written by the owner under Bu Nasser's rules; letter states, Khalīlī strings and baḥr/qāfiya labels derived by rule. Datasheet: `docs/datasheet_DS03.md`.
2. **Task and engine.** The task (printed hemistich → pronunciation → rhythm and rhyme verdict) and the Expert Rules engine: letter states → `/` `0` string → hard checks R1/R2/F1 → asbāb/awtād → taf'īlāt → baḥr templates → per-class consistency. Deterministic, no LLM. Verdicts cover wazn and qāfiya only.
3. **Benchmark.** A frozen protocol (below), baselines (lexicon lookup, feature CRF, ByT5 + LoRA, hosted LLMs once run) and an error-injection slice.

## Frozen evaluation protocol (from T2; code in `pipeline/eval/`)
- Splits are poem-level: train 316 / val 316 / test 696 hemistichs (15 / 14 / 29 poems). Test is run once per model, after configuration on val (`final_test.py`).
- Sets reported everywhere: full, poet-disjoint (poems whose poet has no train poem), clean (541 lines whose last change involved no template; frozen list, sha256 in `docs/plans/gold_audit_2026-11-05.md`). On test also without the two weak poems (ZAY-0149, TAN-0045).
- Metrics: reading exact match and CER (NFC-normalised); letter-state accuracy and per-class F1 (silver labels); verdict accuracy against the gold wazn / qāfiya verdict reached from the *predicted* reading; P/R/F1 on broken lines; 95 % poem-level bootstrap CIs (1000 resamples).
- Single-bayt mode: each bayt scanned alone. OOV rate (printed words not in train) is printed next to every table.
- Expert Rules post-filter: R1/R2/F1 on the full reading, applied to model output (best beam candidate that passes); every model row is shown with and without.
- Reference rows: the always-سليم majority row and the gold-reading ceiling (316 / 316 on val).

## Results table skeleton
Filled from `results/*.md` by `make eval`; no number is typed by hand.

| model | reading CER | exact | state acc | wazn verdict acc | qāfiya acc | broken F1 | OOV |
|---|---|---|---|---|---|---|---|
| lexicon lookup | | | | | | | |
| feature CRF (states only) | n/a | n/a | | n/a | n/a | n/a | |
| ByT5 + LoRA r16 | | | | | | | |
| + Expert Rules post-filter | | | | | | | |
| hosted LLM, zero-shot (not yet run) | | | | | | | |
| hosted LLM, few-shot k=5 (not yet run) | | | | | | | |
| gold reading through the engine (ceiling) | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | |

Each row on full / poet-disjoint / clean, val and test. Learning curve (100/200/300/all lines) for the CRF and ByT5. Error injection: recall by error type (`results/error_injection.md`).

## Limitations
- **Gold partly scanner-shaped.** 787 of 1,328 readings were adjusted or edited with a baḥr template in view; only 541 are template-untouched. Even those were reviewed with scan columns available, so they are template-untouched, not scanner-blind.
- **Thin data.** 316 train lines, 14 val poems; about 61 % of val word tokens are not in train, and 99 % of val lines contain one. Intervals are wide (broken lines: 20 in val).
- **Single expert.** One expert and one owner; no agreement statistic can be given. Test gold was produced by correcting model drafts (datasheet), which anchors the corrections.
- **Silver letter states.** Printed-letter labels come from an alignment and are a lossy view of the reading (gold states realised as a reading reproduce the gold wazn verdict on 125 of 316 val lines).
- **LLM contamination.** The poems come from published books; hosted LLMs may have seen them. The planned probe (sadr of the first bayt of each test poem, does the model complete the ʿajuz) covers 29 poems, not 50: the test split has 29.
- **Scope.** Wazn and qāfiya only; laḥn is not judged; some poems have no baḥr name yet (9) and 73 lines are kasr candidates awaiting the expert.
- The engine and the gold were developed together, so engine fit numbers are not an independent accuracy.

## Related work (draft paragraph; verify every citation before use)
Arabic diacritization has moved from rule and feature systems to pretrained models. Fine-Tashkeel fine-tunes token-free ByT5 models for diacritic restoration, which is the checkpoint we adapt here. Sadeed and its benchmark SadeedDiac-25 fine-tune a small language model for diacritization and publish a new evaluation set; CATT is a character-based Transformer for Arabic tashkeel. NADI 2025 Subtask 3 targets diacritic restoration for dialectal Arabic, the closest shared task to our setting, but it asks for the diacritized *written* form, not the phonetic reading a poem is scanned on. For poetry, Ashaar analyses and generates Classical Arabic verse (meter, diacritization, rhyme), and AraPoemBERT is a BERT model pretrained on Arabic poetry that classifies meter, sub-meter, rhyme, sentiment and poet gender on Classical and Fuṣḥā poems. Gulf-region encoders such as SaudiBERT and AraRoBERTa-style dialect models give dialect-aware representations that can serve as comparison encoders. Prior Arabic meter-classification work (for example bidirectional recurrent models over diacritized verse, and the BiLSTM meter and diacritization study in our reference set) assumes Classical meters (Khalīlī baḥrs) and diacritized or diacritizable Fuṣḥā text. Benchmarks of LLMs on Arabic poetry (e.g. Fann or Flop) cover classical and modern verse and show that models are weak at poetic form.

**The gap.** No prior work, as far as we found, (a) covers Emirati Nabati verse, (b) scans dialect poetry pronunciation-first, i.e. from a phonetic reading rather than from standard diacritics, or (c) provides expert-confirmed phonetic gold for such verse with a rule engine that explains each verdict. This is a claim about the literature we reviewed and must be re-checked against a systematic search before submission.
