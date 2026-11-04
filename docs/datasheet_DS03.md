# Datasheet — DS03 reading gold (pronunciation, letter states, metre labels)

**Status (4 Nov 2026, freeze tag `ds03-freeze-2026-11-04`):** 58 poems; 1,328 hemistichs carry a confirmed owner reading (train 316, val 316, test 696). 1,326 are scanned; 2 are excluded from the metre (see Exclusions). Method: Expert Rules, DS03-v3 (`docs/knowledge/METHODOLOGY.md`, ADR-0007). Allocation targets of 31 Oct (ADR-0006: train ≈300, val ≈200, test ≈450) are met and exceeded: every line of the 58 poems now has a confirmed reading.

## What it is
- Whole poems from all three DS01 splits (Zayed and Bin Mitrif, `phase1_use`; plus 5 Bin Tannaf poems in train as noisy-OCR training text, owner decision 31 Oct 2026). One row per hemistich.
- The owner writes the phonetic `reading` (ADR-0003). Letter states, the Khalīlī string and the metre labels are derived from it by the engine (`src/emirati_poetry/wazn/`, no LLM).

## The method (Expert Rules, v3)
The 2s-and-3s scanning of the 31 Oct state is **dropped** (no divider rules, no group exclusivity, no Pattern A/B). A reading is scanned in this order only:
1. letter states → the Khalīlī string (`/` moving, `0` sākin);
2. hard checks, as **flags for the owner, never edits**: R1 (at most two moving letters in a row), R2 (two sākins meet only at the end of a word or shaṭr), F1 (a shaṭr ends on a moving letter);
3. asbāb and awtād → taf'īlāt (22 forms, `config/tafilat_v3.json`) → baḥr templates (32 forms);
4. **consistency per class**: every ṣadr is compared with the poem's ṣadrs and every ʿajuz with its ʿajuz (a mashṭūr poem is one class). The class reference is the owner's anchor taf'īlāt where she wrote them (106 of 116 classes, 55 poems), otherwise the majority string of the class after the fold.

A line is **سليم** (fits) in one of three ways, always reported separately:
- **strict**: its own string equals the class reference;
- **with licences**: the two-sākin fold inside a word (the owner's readings are phonetic, so a word can end in two sākins and the metre hears the second as moving), tanwīn, khazm, ḍarb, and the poem-level licence السجع;
- **with zihāf**: a listed Nabati zihāf of a foot, which drops the sākin of a sabab only (خبن of مستفعلن, قبض of مفاعيلن in the ḥashw, كف of فاعلاتن, and the خبب variants in الخبب). The watad is never touched and nothing that makes three moving letters is accepted. A zihāf in the last foot is `review`, never silently accepted.

Everything else is **kasr** or **review** (flagged). The labels مفاعي and مستف are removed (فعولن, فاعل).

## Fit numbers (1,326 scanned lines, corpus-wide)

| fit | lines | share |
|---|---|---|
| strict | 1,042 | 78.6 % |
| with licences | 1,181 | 89.1 % |
| with licences and zihāf (template-fitting, سليم) | **1,231** | **92.8 %** |
| kasr / flagged | 95 | 7.2 % |

By split, سليم of scanned lines: train 299 / 316, val 296 / 316, test 636 / 694. Of the 95 lines that do not fit, 73 are kasr candidates and 22 carry an R1/R2/F1 flag. The old 2/3 method gave 918 with licences; the current numbers are not comparable to it line for line (different rules), only in size.

## How the readings were produced (`marks_source`, last change per line)

| group | lines | what it means |
|---|---|---|
| hand-typed (`hand`) | 96 | typed by the owner, no template involved |
| drafts corrected by the owner (`owner-corrected`) | 373 | model drafts (lexicon, then Claude Sonnet 5.5) corrected by the owner; no template involved |
| drafts confirmed as they were (`llm-fewshot:*`) | 14 | |
| writing-rule fixes and reviewer-accepted | 58 | the owner's pronunciation-writing rules applied, and a third reviewer's proposals the owner accepted; not metre-based |
| edited by the owner on the anchors sheet (`owner-anchor-*`) | 76 | the owner's own edits while the engine's template was visible |
| **engine-proposed corrections with the template as a hint** | **711** | pronunciation adjusted toward the class template, each accepted by the owner's instruction: learned kasra rule 359, poem balancing 215, junction patterns 45 + 37, metre-guided harakāt 42, doubled-final/فَعِل 11, article lām 2 |

So **541 readings are untouched by any template** (96 + 373 + 14 + 58) and **787 were adjusted or edited with a template in view** (711 + 76). Each such line carries its tag, the review workbooks list every change with the moves used, and backups of every state are in `data/backup/`. The tag records the last change only. **Use:** because the engine is judged against readings that were partly corrected toward it, every engine result must be reported twice: on all 1,328 lines and on the 541 untouched ones. Test gold was produced by correcting model drafts (31 Oct note below); any LLM baseline must run separately with no access to the owner's lexicon or examples.

## Poem balance (METHODOLOGY §11.4)
A poem is not cancelled for a few broken lines; it carries the size of its error. Per poem: `pct_lines` = lines سليم ÷ lines; `pct_bayts` = bayts in which both shaṭrs are سليم ÷ bayts (a bayt is clean only if both are); `broken_bayts` = the bayt numbers; `band` = **balanced** 100 % of lines, **minor** ≥ 90 %, **partial** ≥ 70 %, **weak** < 70 %. The band describes the data, not the poet. Fields: `poem_analysis.jsonl`, `poem_labels.csv`, `poems_master.jsonl`.

| split | poems | balanced | minor | partial | weak | clean bayts |
|---|---|---|---|---|---|---|
| train | 15 | 5 | 8 | 2 | 0 | 141 / 158 (89.2 %) |
| val | 14 | 6 | 4 | 4 | 0 | 140 / 158 (88.6 %) |
| test | 29 | 12 | 10 | 5 | 2 | 294 / 347 (84.7 %) |
| **all** | **58** | **23** | **22** | **11** | **2** | **575 / 663 (86.7 %)** |

**Included, not excluded:** the 2 weak and 11 partial poems stay in the data with their percentage and broken bayts.

| poem | split | band | lines سليم | bayts clean | broken bayts |
|---|---|---|---|---|---|
| ZAY-0149 | test | weak | 50.0 % | 16.7 % | 1, 2, 4, 5, 6, 7, 9, 10, 11, 12 |
| TAN-0045 | test | weak | 55.0 % | 30.0 % | 3, 4, 6, 7, 8, 9, 10 |
| ZAY-0018 | val | partial | 70.0 % | 60.0 % | 1, 5 |
| MIT-0063 | val | partial | 71.4 % | 57.1 % | 2, 4, 6 |
| ZAY-0059 | train | partial | 75.0 % | 50.0 % | 1, 6, 8, 9, 10 |
| ZAY-0198 | test | partial | 78.1 % | 56.2 % | 8, 9, 10, 11, 12, 13, 16 |
| MIT-0025 | test | partial | 80.0 % | 60.0 % | 5, 7, 8, 9 |
| ZAY-0040 | train | partial | 83.3 % | 66.7 % | 3, 4, 7, 11 |
| TAN-0060 | val | partial | 85.0 % | 70.0 % | 4, 5, 9 |
| ZAY-0136 | val | partial | 85.3 % | 70.6 % | 3, 6, 14, 15, 17 |
| ZAY-0154 | test | partial | 86.1 % | 77.8 % | 2, 7, 12, 17 |
| MIT-0090 | test | partial | 87.5 % | 75.0 % | 2, 6, 7 |
| MIT-0107 | test | partial | 87.5 % | 75.0 % | 2, 11, 12 |

Both weak poems are in the test split, so test-split metre results must be shown with and without them. Nine poems have no baḥr name yet (MIT-0042, 0055, 0063, 0090, TAN-0045, ZAY-0034, 0136, 0149, 0198); their references are majority strings, not listed templates.

## Exclusions
- MIT-0107 bayt 1 (both shaṭrs): the owner's ruling, not by the poet; a lone bayt printed above the poem with a different metre. The reading stays in the workbook; the line is not scanned (`src/emirati_poetry/config/bayt_exclusions.tsv`). Whether to detach it from the DS01 poem text is open (owner decides).
- Poems flagged in `manual_review.EXTRA_FLAGS` remain excluded from selection as before.

## Provenance and quality
- Source of the text: DS01 (`poem_id` → book and page). Source of the reading: the owner. Rows marked `disputed` are ruled on by Bu Nasser, each ruling logged in `docs/expert-rulings.md`.
- Quality comes from the expert's rulings, the engine's checks (flags, fit, balance) and the owner's line-by-line review. One expert; no agreement statistics.

## Files (git-ignored; RIGHTS.md)
- `data/ds03/owner/prosodic_emirati_pronunciation.xlsx`: the gold (`reading`, `marks_source`). Backed up before every write.
- `data/ds03/tables/`: `readings.jsonl`, `scans.jsonl`, `verdicts.jsonl`, `poem_analysis.jsonl` (with `balance`), `poem_labels.csv`.
- `data/ds03/exports/`: `poems_master.jsonl`, `train_seq2seq.jsonl`, `lexicon_variants.json`, `poem_locks.json`.
- Reports: `data/reports/rescan_2026-11-04/` (`summary.md`, review workbook, `rescan.jsonl`), `data/reports/rescan_2026-11-03/` (reading checks, third-reviewer comparison). Review workbooks of the learned-pattern rounds and of balancing are in `data/ds03/owner/`.

## Open
- For Bu Nasser: the watad shift (مستفعلن ⇄ فاعلاتن inside a foot, 146 lines; rejected by the zihāf rules, so kasr), the 9 poems without a baḥr name, v3 §13 questions.
- 57 anchor rows are still empty; 96 lines do not map to a template. Each can be fixed later without changing the method (`make balance` is a dry run; applying is the owner's decision).
- TODO(expert): the conventions for tanween, آ and dagger alif; the dialect pronunciation rules themselves.

## How the test gold readings were produced (31 Oct 2026)
The test gold readings are produced by the owner **correcting model drafts**, not by typing from scratch. Drafts: word lexicon from the owner's confirmed train/val readings (`pipeline/ds03_lexicon.py`) first, then Claude Sonnet 5.5 with the owner's most similar lines, rules as fallback; the source of every word is recorded (`data/ds03/lexicon/sources_*.csv`). Drafts stay `draft` until the owner changes or confirms them; Bu Nasser's 124 test lines are untouched. Because the drafts anchor the owner, any LLM baseline reported in evaluation must be run separately, with no access to the owner's lexicon or examples. Blind check on two held-out val poems: word agreement 33 % and 41 % (see `docs/expert-rulings.md`). From 3 to 4 Nov 2026 a further, tagged layer of template-informed corrections was added (table above).
