# Datasheet — DS03 reading gold (pronunciation, letter states, meter labels)

**Status (4 Nov 2026, freeze tag `ds03-freeze-2026-11-04`):** 58 poems; 1,328 hemistichs carry a confirmed owner reading (train 316, val 316, test 696). 1,326 are scanned; 2 are excluded from the meter (see Exclusions). Method: Expert Rules, DS03-v3 (`docs/knowledge/METHODOLOGY.md`, ADR-0007). Allocation targets of 31 Oct (ADR-0006: train ≈300, val ≈200, test ≈450) are met and exceeded: every line of the 58 poems now has a confirmed reading.

## What it is
- Whole poems from all three DS01 splits (Zayed and Bin Mitrif, `phase1_use`; plus 5 Bin Tannaf poems in train as noisy-OCR training text, owner decision 31 Oct 2026). One row per hemistich.
- The owner writes the phonetic `reading` (ADR-0003). Letter states, the Khalīlī string and the meter labels are derived from it by the engine (`src/emirati_poetry/wazn/`, no LLM).

## The method (Expert Rules, v3)
The 2s-and-3s scanning of the 31 Oct state is **dropped** (no divider rules, no group exclusivity, no Pattern A/B). A reading is scanned in this order only:
1. letter states → the Khalīlī string (`/` moving, `0` sākin);
2. hard checks, as **flags for the owner, never edits**: R1 (at most two moving letters in a row), R2 (two sākins meet only at the end of a word or shaṭr), R3 (the first letter of a shaṭr is moving; Bu Nasser, 6 Nov 2026), F1 (a shaṭr ends on a moving letter);
3. asbāb and awtād → feet (taf'īlāt; 21 forms, `config/tafilat_v3.json`; each also in the notes' syllable writing ب – 0) → meter templates (34 listed forms and their 29 extended (مذال) forms ending in ان/ات, Bu Nasser 6 Nov 2026). Every line and every class reference is written twice, `/0` and ب – 0, divided into feet with ` | ` (the separator is essential, Bu Nasser 9 Nov 2026; `khalili_divided`, `khalili_syllabic`, `division.origin`); the free division tries the longer foot of a pair first (فاعلاتن before فاعلن, مفاعيلن before فعولن) and falls back to the shorter;
4. **consistency per class**: every ṣadr is compared with the poem's ṣadrs and every ʿajuz with its ʿajuz (a mashṭūr poem is one class). The class reference is the owner's anchor taf'īlāt where she wrote them (106 of 116 classes, 55 poems), otherwise the majority string of the class after the fold.

A line is **سليم** (fits) in one of three ways, always reported separately:
- **strict**: its own string equals the class reference;
- **with licences**: the two-sākin fold inside a word (the owner's readings are phonetic, so a word can end in two sākins and the meter hears the second as moving), tanwīn, khazm, ḍarb, and the poem-level licence السجع;
- **with zihāf**: a listed Nabati zihāf of a foot, which drops the sākin of a sabab only (خبن of مستفعلن, قبض of مفاعيلن in the ḥashw, كف of فاعلاتن, and the خبب variants in الخبب). The watad is never touched and nothing that makes three moving letters is accepted. A zihāf in the last foot is `review`, never silently accepted. **Bu Nasser does not agree with this layer (6 Nov 2026)**; the owner decided on 9 Nov 2026 that it stays, **as the last priority**: a line is tested strictly, then by licence, then by deviation, and counted once; the balancing searches deviation-only lines for a correction that reaches a strict or licence fit. It remains switchable (`engine.ZIHAF_LAYER`); off, a deviation-only line is a kasr candidate.

Everything else is **kasr** or **review** (flagged). The labels مفاعي, مستف and فاعلا are removed (فعولن, فاعل, فاعلن).

## Fit numbers (1,326 scanned lines, corpus-wide)

| fit | lines | share |
|---|---|---|
| strict | 1,065 | 80.3 % |
| with licences | 1,215 | 91.6 % |
| with licences and deviations (zihāf, the last tier; template-fitting, sound) | **1,238** | **93.4 %** |
| kasr / flagged | 88 | 6.6 % |

(9 Nov 2026 scan, after the owner's 44 corrections of that day — the 13 lines that started on a still letter and 31 balance lines — and 5 balance proposals she approved; 6 Nov: 1,042 / 1,182 / 1,231.) By split, sound lines of scanned lines: train 300 / 316, val 295 / 316, test 643 / 694 (test without the two weak poems 619 / 650). Of the 88 lines that do not fit, 69 are kasr candidates and 19 carry an R1/R2/F1 flag (R1 15, R2 9, F1 1; no R3 left). The deviation tier carries 23 lines (خبن 17, طي 9, كف 2, قبض 1); with it off, 1,215 lines are sound and the bands are 21 / 21 / 13 / 3. The old 2/3 method gave 918 with licences; the current numbers are not comparable to it line for line (different rules), only in size.

## How the readings were produced (`marks_source`, last change per line)

| group | lines | what it means |
|---|---|---|
| hand-typed (`hand`) | 94 | typed by the owner, no template involved |
| drafts corrected by the owner (`owner-corrected`) | 361 | model drafts (lexicon, then Claude Sonnet 5.5) corrected by the owner; no template involved |
| drafts confirmed as they were (`llm-fewshot:*`) | 13 | |
| writing-rule fixes and reviewer-accepted | 57 | the owner's pronunciation-writing rules applied, and a third reviewer's proposals the owner accepted; not meter-based |
| edited by the owner with the template in view (`owner-anchor-*`, `owner-review-2026-11-09`, 7 re-typed `owner-balance-2026-11-09`) | 94 | her own edits on the anchors sheet (75), her fixes of the lines that started on a still letter, typed in the re-scan review workbook (12), and 7 balance proposals she re-typed her own way |
| **engine-proposed corrections with the template as a hint** | **709** | pronunciation adjusted toward the class template, each accepted by the owner's instruction: learned kasra rule 350, poem balancing 204 + 24 + 5 (9 Nov, the last five approved as a batch with the deviation decision), junction patterns 41 + 32, meter-guided harakāt 42, doubled-final/فَعِل 11 |

So **525 readings are untouched by any template** (94 + 361 + 13 + 57; 541 before 9 Nov 2026, when 16 of the day's 49 changed lines fell on untouched lines) and **803 were adjusted or edited with a template in view** (709 + 94). Each such line carries its tag, the review workbooks list every change with the moves used, and backups of every state are in `data/backup/`. The tag records the last change only. **Use:** because the engine is judged against readings that were partly corrected toward it, every engine result must be reported twice: on all 1,328 lines and on the 525 untouched ones. Test gold was produced by correcting model drafts (31 Oct note below); any LLM baseline must run separately with no access to the owner's lexicon or examples.

## Poem balance (METHODOLOGY §11.4)
A poem is not cancelled for a few broken lines; it carries the size of its error. Per poem: `pct_lines` = lines سليم ÷ lines; `pct_bayts` = bayts in which both shaṭrs are سليم ÷ bayts (a bayt is clean only if both are); `broken_bayts` = the bayt numbers; `band` = **balanced** 100 % of lines, **minor** ≥ 90 %, **partial** ≥ 70 %, **weak** < 70 %. The band describes the data, not the poet. Fields: `poem_analysis.jsonl`, `poem_labels.csv`, `poems_master.jsonl`.

| split | poems | balanced | minor | partial | weak | clean bayts |
|---|---|---|---|---|---|---|
| train | 15 | 7 | 6 | 2 | 0 | 142 / 158 (89.9 %) |
| val | 14 | 5 | 4 | 5 | 0 | 139 / 158 (88.0 %) |
| test | 29 | 13 | 10 | 4 | 2 | 300 / 347 (86.5 %) |
| **all** | **58** | **25** | **20** | **11** | **2** | **581 / 663 (87.6 %)** |

(9 Nov 2026; 6 Nov: 23 / 22 / 11 / 2.)

**Included, not excluded:** the 2 weak and 11 partial poems stay in the data with their percentage and broken bayts.

| poem | split | band | lines سليم | bayts clean | broken bayts |
|---|---|---|---|---|---|
| ZAY-0149 | test | weak | 54.2 % | 25.0 % | 1, 2, 4, 6, 7, 9, 10, 11, 12 |
| TAN-0045 | test | weak | 55.0 % | 30.0 % | 3, 4, 6, 7, 8, 9, 10 |
| MIT-0063 | val | partial | 71.4 % | 57.1 % | 2, 4, 6 |
| ZAY-0059 | train | partial | 75.0 % | 50.0 % | 1, 6, 8, 9, 10 |
| MIT-0025 | test | partial | 80.0 % | 60.0 % | 5, 7, 8, 9 |
| TAN-0060 | val | partial | 80.0 % | 60.0 % | 4, 5, 8, 9 |
| ZAY-0018 | val | partial | 80.0 % | 80.0 % | 5 |
| MIT-0090 | test | partial | 83.3 % | 66.7 % | 2, 6, 7, 10 |
| ZAY-0040 | train | partial | 83.3 % | 66.7 % | 3, 4, 7, 11 |
| ZAY-0198 | test | partial | 84.4 % | 68.8 % | 8, 10, 12, 13, 16 |
| MIT-0107 | test | partial | 87.5 % | 75.0 % | 2, 11, 12 |
| ZAY-0036 | val | partial | 87.5 % | 75.0 % | 1, 4 |
| ZAY-0136 | val | partial | 88.2 % | 76.5 % | 6, 14, 15, 17 |

(9 Nov 2026, after the owner's fixes and the five approved proposals. ZAY-0154 left the partial band; ZAY-0036 entered it: two lines she re-typed fit no reference and stand as her reading, see `docs/expert-rulings.md`, 9 Nov, and `config/owner_holds.tsv`.)

Both weak poems are in the test split, so test-split meter results must be shown with and without them. Seven poems have no engine baḥr name yet (MIT-0055, 0063, TAN-0045, ZAY-0034, 0136, 0149, 0198); their references are majority strings, not listed templates. Two of them carry the expert's name instead (`bahr_expert`, 6 Nov 2026): MIT-0063 الونة النبطي (mapping and open questions in `docs/experiments/2026-11-06_MIT-0063_wanna_map.md`); MIT-0090 is الهجيني by both the expert and, since the three-foot forms were added, the engine. MIT-0042 is now اللعبوني through its مذال form.

## Exclusions
- MIT-0107 bayt 1 (both shaṭrs): the owner's ruling, not by the poet; a lone bayt printed above the poem with a different meter. The reading stays in the workbook; the line is not scanned (`src/emirati_poetry/config/bayt_exclusions.tsv`). Whether to detach it from the DS01 poem text is open (owner decides).
- Poems flagged in `manual_review.EXTRA_FLAGS` remain excluded from selection as before.

## Provenance and quality
- Source of the text: DS01 (`poem_id` → book and page). Source of the reading: the owner. Rows marked `disputed` are ruled on by Bu Nasser, each ruling logged in `docs/expert-rulings.md`.
- Quality comes from the expert's rulings, the engine's checks (flags, fit, balance) and the owner's line-by-line review. Rules from one expert (Bu Nasser), spot audits by a second expert as a third eye; no agreement statistics.

## Files (git-ignored; RIGHTS.md)
- `data/ds03/owner/prosodic_emirati_pronunciation.xlsx`: the gold (`reading`, `marks_source`). Backed up before every write.
- `data/ds03/tables/`: `readings.jsonl`, `scans.jsonl`, `verdicts.jsonl`, `poem_analysis.jsonl` (with `balance`), `poem_labels.csv`.
- `data/ds03/exports/`: `poems_master.jsonl`, `train_seq2seq.jsonl`, `lexicon_variants.json`, `poem_locks.json`.
- Reports: `data/reports/rescan_2026-11-04/` (`summary.md`, review workbook, `rescan.jsonl`), `data/reports/rescan_2026-11-03/` (reading checks, third-reviewer comparison). Review workbooks of the learned-pattern rounds and of balancing are in `data/ds03/owner/`.

## Open
- For Bu Nasser: the watad shift (مستفعلن ⇄ فاعلاتن inside a foot, 146 lines; rejected by the zihāf rules, so kasr), the 7 poems without a baḥr name, MIT-0063 Q-a to Q-c, v3 §13 questions. For the owner: whether the zihāf layer stays after his objection (6 Nov 2026).
- `data/ds03/tables/` and `poems_master.jsonl` now carry the notes' syllable notation (`khalili_syllabic`, `reference_*_syllabic`: ب moving, – moving + sākin, 0 a lone sākin, | between feet) beside the `/0` string; the `/0` string remains the identity.
- 57 anchor rows are still empty; 96 lines do not map to a template. Each can be fixed later without changing the method (`make balance` is a dry run; applying is the owner's decision).
- TODO(expert): the conventions for tanween, آ and dagger alif; the dialect pronunciation rules themselves.

## How the test gold readings were produced (31 Oct 2026)
The test gold readings are produced by the owner **correcting model drafts**, not by typing from scratch. Drafts: word lexicon from the owner's confirmed train/val readings (`pipeline/ds03_lexicon.py`) first, then Claude Sonnet 5.5 with the owner's most similar lines, rules as fallback; the source of every word is recorded (`data/ds03/lexicon/sources_*.csv`). Drafts stay `draft` until the owner changes or confirms them; Bu Nasser's 124 test lines are untouched. Because the drafts anchor the owner, any LLM baseline reported in evaluation must be run separately, with no access to the owner's lexicon or examples. Blind check on two held-out val poems: word agreement 33 % and 41 % (see `docs/expert-rulings.md`). From 3 to 4 Nov 2026 a further, tagged layer of template-informed corrections was added (table above).
