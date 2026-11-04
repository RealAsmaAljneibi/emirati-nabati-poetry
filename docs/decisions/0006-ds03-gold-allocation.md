# ADR-0006: DS03 gold allocation for a November model

Date: 2026-10-31
Status: Accepted (owner decision, 31 Oct 2026). Supersedes the 28 Oct selection of 35 val + test poems (ADR-0003) and the
spec's "Nov: training 0 (rules)".

## Context
ADR-0005 turns a typed reading into 2s and 3s, a meter and a verdict with rules. Those rules only work on a fully
diacritised reading. Users and book text have no harakat, so a trained step must turn a raw line into its Emirati reading
(letter states). The submitted course proposal (owner's NLP proposal, Nov 2026; not in the repo) promises, for phase 1,
classical vs neural comparisons (a character BiLSTM-CRF and ByT5-small letter-state tagger) on about 1,500–2,000 training
hemistichs (300–500 gold + silver), 200–300 validation and about 500 gold test; the course grades fine-tuning. A plan that
puts all typing in val and test (844 lines) and trains in May fits a rules-only system, not that proposal.

## Decision
1. **Gold targets (same total typing, rebalanced):** train ≈300 hemistichs (10–12 poems), val ≈200 (≈8 poems), test ≈450
   (≈18 poems). Allocated in `src/emirati_poetry/config/ds03_gold_allocation.tsv`: train 316 (15 poems), val 194 (9),
   test 452 (20) = 962 lines.
2. **Splits are frozen.** DS01's poem-level split (exchange groups together) is the only split; no poem moves between splits
   to reach a number. Poems not in the allocation stay in their split as `gold_priority = reserve`.
3. **Train gold** = the 9 Zayed poems Bu Nasser already marked (cheapest) + the MIT-0035 pilot + 4 Bin Tannaf poems
   (TAN-0012, 0046, 0064, 0065) + 1 Bin Mitrif poem (MIT-0017). Bin Tannaf is on purpose (owner decision): its OCR text is
   noisy and the model must learn imperfect book lines. Tannaf stays `phase1_use = false` for the rest.
4. **Typing order** (`typing_order` in the poems sheet): 1 val (tune the rules first), 2 train, 3 test. Test is hand-marked
   only (no LLM drafts) and is not looked at while tuning.
5. **Silver** = LLM drafts (`reading_suggested`) for further train poems, kept only if they scan with their poem's pattern.
   They are never confirmed, never in val/test, and are used as an ablation. Rules cannot make silver: they turn a reading
   into states, nothing turns book text into a reading.
6. **Drafts and Bu Nasser's marks in `reading`** (owner rulings, 31 Oct 2026, replacing the earlier "drafts never enter
   `reading`"). Hand-typed text is never overwritten. `prefill_reading.py fill` copies `reading_suggested` into `reading` only
   where it is empty, train and val only (test stays empty, so test gold is not built from LLM drafts): `marks_source` = model
   name, status `draft`, `prefilled = yes`. A pre-filled line is the owner's only when she changes it (`owner-corrected`) or
   confirms it; unchanged it stays an LLM draft and is never gold or exported as confirmed. Bu Nasser's marks are stored as
   supplied (source `expert`, status `confirmed`); his unmarked letters are kept (state `u`, check `unmarked_expert`), their
   `/` or `0` waits for 3 Nov, and an owner edit wins. 2s/3s, taf'īlāt and pattern layers are frozen until the guidelines are
   confirmed on 3 Nov; the `/` and `0` layer stays.
7. **Poet-disjoint slice.** The split stays poem-level (ADR-0002). The test poems whose poet has no poem in DS01 train are
   a separate slice (`data/ds03/tables/poet_disjoint_slice.csv`, `pipeline/poet_disjoint_slice.py`), reported separately in
   every evaluation: 7 poems, 6 poets. This **deviates from the NLP proposal**, which calls the test set poet-disjoint; with
   27 poets and three of them holding 348 of 500 poems a full poet-disjoint split is not possible. Three of the seven
   (ZAY-0094, ZAY-0198, ZAY-0227) were made gold; the other four stay out of the workbook for now. Test gold was then 23 poems,
   about 534 lines; to get back under 450 the owner had MIT-0079, MIT-0115 and MIT-0107 moved to reserve (test gold: 20 poems, 446 lines).
8. **Emirati poets only.** Poems by non-Emirati poets (ZAY-0217, ZAY-0221, TAN-0113) moved from DS01 to the Khaleeji
   originality database; DS01 is 500 poems (train 334, val 63, test 103).
7. **Duplicates removed from the corpus** (owner instruction): the Tannaf book prints four poems twice (pp. 214–218 repeat
   pp. 88–103). The later printings TAN-0118, 0120, 0121, 0122 were deleted from DS01 (first printing kept); the riwāya pair
   TAN-0058 / KHA-0042 is a labelled variant and stays. A near-duplicate of a val poem sat in test; it is gone.

## Alternatives rejected
- **Rules-only November, neural in May.** Breaks the proposal and leaves no model to compare with the LLM baselines.
- **Move test poems into train.** Changes the owner's split, shrinks the test and would leak between splits; the allocation
  only changes which poems are typed first.
- **Silver from rules.** Not possible (above). **Silver from `reading_suggested` without a scan filter:** would teach the
  model the drafter's mistakes.

## Consequences
The workbook holds 1,330 lines; 962 are gold targets, of which 56 were already typed. About 292 train lines are drafts to
correct; the rest are typed (Bu Nasser's marks as a head start where he has them). The training export still takes confirmed
readings only (ADR-0005, decision 8): until readings are confirmed there are no training rows, and silver would need an
explicit labelled exception for the ablation.

> **Note (3 Nov 2026):** the 2s/3s layer and Pattern A/B mentioned above were dropped by ADR-0007 (`0007-khalili-asbab-template-scanning.md`). This record is kept as history.
