# Experiment log — DS03 scan pipeline

One entry per trial. A trial is a setting of the scan run over the owner's 1,328 confirmed readings (58 poems) with no change to any
reading. "Strict" = the line's own string equals its class reference; "with licences" = fits through an allowed licence
(METHODOLOGY §11). Numbers are from `data/reports/rescan_<date>/`. Decisions are in `docs/expert-rulings.md`; the method in ADR-0007.

| # | Date | Trial | Strict | With licences | Flagged (R1/R2/F1) | Classes with a majority | Decision |
|---|---|---|---|---|---|---|---|
| T0 | 30 Oct – 2 Nov 2026 | 2s and 3s, divider rules, Pattern A/B, licences (retired method; code removed 4 Nov 2026, last in git at `ca0379c`) | 459 | 918 | — (issues, not flags) | — (poem blueprints) | Dropped 3 Nov (expert does not prefer it) |
| T1 | 3 Nov 2026 | Expert Rules v3.2: Khalīlī string, R1/R2/F1, ṣadr-with-ṣadrs / ʿajuz-with-ʿajuz, exact-string reference, licences line-by-line | 477 | 719 | 192 lines | 35 / 116 | Numbers too low for poems the owner knows to be سليم → investigated (T2–T6) |
| T2 | 3 Nov 2026 | Reading checks against «ما يُنطق يُكتب / ما لا يُنطق لا يُكتب»: unmarked letters 2, R1 lines 74, two-sākin junctions between words 118, hidden alif 8, alif with vowel 9, alif al-waṣl with vowel 7, F1 2, tanwīn mark 1 | — | — | — | — | Owner to check (`reading_checks_2026-11-03.xlsx`); readings stay as written |
| T3 | 3 Nov 2026 | What-if: helping vowel before a word that starts with a sākin, after a sākin (H1) | 489 (exact) | — | 87 | 28 / 116 | Not applied; the 118 junctions go to the owner |
| T4 | 3 Nov 2026 | What-if: fold the second of two sākins inside a word to moving BEFORE choosing the reference (H4 = the two_sukun licence applied before the vote) | 728 (exact after fold) | — | 182 | 91 / 116 | **Adopted 4 Nov** (owner) |
| T5 | 3 Nov 2026 | What-if: T4 + zihāf-level comparison (a sabab `/0` may be heard as `/` anywhere) | 891 | — | 182 | — | Not applied: which zihāf Nabati allows mid-line is a question for Bu Nasser |
| T6 | 3 Nov 2026 | What-if: H1 + H4 | 736 | 935 at zihāf level | 113 | 81 / 116 | Not applied (H1 part) |
| T7 | 4 Nov 2026 | **Fold implemented in the engine** (`engine.fold`, before `consistency.reference`); primary taf'īlāt first when forms share a string; strict now means "no fold needed" | 431 | 779 | 192 | 81 / 116 | Current method. Custom poems 17 → 9; naming review 21 → 15 |
| T8 | 4 Nov 2026 | Third reviewer's column (`train_second_eye.xlsx`, 102 train lines): 56 marks-only, 46 letter differences; metre string unchanged in 51 of 102; vs the class reference, owner fits 27 / reviewer 20 | — | — | — | — | Comparison file `second_eye_train_2026-11-04.xlsx`; owner decides line by line; nothing imported |
| T9 | 4 Nov 2026 | Owner-accepted readings merged (216 lines: anchors 17 > rules 125 > reviewer 74) | 436 | 781 | 199 | 80 / 116 | Applied (owner's instruction, backups kept) |
| T10 | 4 Nov 2026 | Owner anchors (first/middle/last bayt) as class reference, vote as check: 8 classes, 4 poems | 436 | 781 | 199 | — | Adopted; all 8 anchors agree with the fold-based vote |
| T11 | 4 Nov 2026 | Learned rule proposal: kasra on the second of two adjacent sākins mid-line (from the owner's 8/8 anchor edits) | would reach 295 more exact lines | — | — | — | Proposed only (`DS03_learned_rule_proposal.xlsx`, 551 lines) |
| T12 | 4 Nov 2026 | Learned kasra rule applied to 551 lines (owner accepted all) | **733** | **808** | 141 | 85 / 116 | Current method and data |
| T13 | 4 Nov 2026 | Metre-guided harakāt proposals (template as hint), 43 approved by Asma | **776** | **851** | — | — | Applied, tagged metre-guided; remaining misses are zihāf-level (170) or madd length (230) |
| T14 | 4 Nov 2026 | Zihāf layer (video-source rules) on top of T13 | 776 | 851 | — | — | +zihāf 865; only 14 of the 170 candidates are zihāf; 146 are a watad shift = kasr under these rules |
| T15 | 4 Nov 2026 | Asma's anchor edits (19 + 6), article lām (9 lines, fitting ones kept), doubled-final/فَعِل (11), junction patterns J1–J4 (45) — all with the no-regression check | see summary | see summary | — | — | Applied; numbers in `data/reports/rescan_2026-11-04/summary.md` |
| T16 | 4 Nov 2026 | Round 4: Asma's 38 anchor edits + 123 anchor rows + epigraph exclusion (2 lines) + learned junction patterns (37 lines, no-regression) | **910** | **990** | 79 | — | +zihāf 1,015 of 1,326 (76.5%) |
| T17 | 4 Nov 2026 | Poem-level balancing (`balance_poems.py`): search over Asma's own move set, ≤ 3 moves, no-regression; 215 lines applied | **1,041** | **1,180** | 22 | — | +zihāf 1,230 of 1,326 (92.8%); 74 kasr + 22 flags left; 22 clean poems |
| T18 | 6 Nov 2026 | Bu Nasser's session rules: R3 flag (initial sākin), مذال twins of every form (final ان/ات), فاعلا removed, three-foot الهجيني (5c/5d), ب – 0 notation, zihāf switch (still on), 1 anchor reading edit | **1,042** | **1,182** | 33 (R3 13) | — | +zihāf 1,231 (92.8%); kasr 62; MIT-0042 → اللعبوني, MIT-0090 → الهجيني; 7 poems unnamed; bands unchanged. With the zihāf layer off: 1,181 سليم, 18 poems change band (decision pending) |
| T19 | 9 Nov 2026 | the owner's 44 corrections applied by script (13 initial-still-letter lines from the review workbook, 31 balance lines); separator written between feet for every line in both writings; long-over-short foot preference explicit; three new owner moves (P20–P22) | **1,062** | **1,210** | 21 (R3 0) | — | +deviations 1,233 (93.0%); kasr 72; bands 25 / 20 / 11 / 2; untouched readings 541 → 529. Deviation layer off: 1,210 sound, bands 21 / 21 / 13 / 3 (ZAY-0036 weak). 7 re-typed lines fit no reference (findings). Balance dry run off-layer: 24 proposals, 92 left. Division complete 1,326 / 1,326 |
| T20 | 9 Nov 2026 (later) | the owner's decisions: deviation layer applied as the last tier; اِ proposed only for a stem she writes with اِ (P24), initial still و given its vowel, in-word shift restricted to the word end, 12 owner holds (lines whose proposal she overturned); the 5 remaining proposals approved and applied (`owner-balance-2026-11-09b`) | **1,065** | **1,215** | 19 | — | +deviations 1,238 (93.4%); kasr 69; bands 25 / 20 / 11 / 2; clean bayts 581 / 663 (87.6%); untouched readings 525. Off-layer: 1,215 sound, bands 21 / 21 / 13 / 3. Before the holds and the tightened shift the dry run offered 20 proposals, 6 of them re-proposing what she had overturned: hence `config/owner_holds.tsv` |

## Notes
- T4 vs T7: the what-if counted "exact after fold" (728); the engine reports the same lines as "with licences" (779 incl. khazm 31,
  tanwīn 27, ḍarb 25) and keeps "strict" for lines that need no fold (431). Both numbers are always reported.
- Flags are unchanged by the fold (192): the fold acts inside a word; R2 is about two sākins meeting across words.
- The previous-method column in the review workbook comes from the backed-up tables of the last 2/3 run
  (`data/backup/ds03_tables_2s3s_20261103/`), not from re-running the legacy code.
- Open for Bu Nasser: zihāf mid-line (T5 would add ≈150 lines); the two-sākin junctions between words (118); the 7 custom poems.
- T18: 11 of the 13 R3 lines were kasr candidates before (same lines, now flagged for the owner instead); ZAY-0219_3_A became سليم through the
  ḍarb licence once its class had a matched (مذال) form; MIT-0090_11_S left the zihāf fit when the poem's division changed to الهجيني.
