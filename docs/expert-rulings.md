# Expert rulings

Dated rulings from Prof. Aidha Masoud / Bu Nasser (or other named experts), and what each
one changed (a rule, a dataset label, a test, a skill Gotcha). Log every session, even if
the answer was "no change needed."

<!-- Format:
## YYYY-MM-DD — <topic>
Question asked:
Ruling:
Changed: <file/skill/dataset + commit or link>
-->

## 2026-10-29 — Zayed vol. 2 exchanges and poet spellings
Question asked: who opens an exchange in المشاكاة and المردّة, and how are poets named that appear under several spellings?
Ruling (owner): in المشاكاة Sheikh Zayed opens every poem and the answer is printed right after it; ZAY-0062 is Zayed's poem (the earlier remark that it is Muhammad bin Rashid's is withdrawn), ZAY-0063 answers it. المردّة is the opposite: the other poet sends, Zayed answers, one answer per poem. A poet printed under several spellings takes the longer spelling.
Changed: `pipeline/manual_review.py` (POET_FIX emptied, POET_SAME), `pipeline/build_dialogue_links.py`, `docs/datasheet_DS01.md`.

## 2026-10-29 — Zayed vol. 2 printed pages; المجاراة
Question asked: are the page numbers computed from the Word file's contents list right?
Ruling (owner): no. In the printed book ZAY-0001 is on p.167, ZAY-0101 on p.279 and ZAY-0227 on p.451 (the last is in the section المجاراة). Bin Mitrif's pdf page matches the printed book. A mujarah is an homage that keeps the rhythm and rhyme of an earlier poem; it is linked to the poem it emulates, is not a conversational reply, and is never reported as plagiarism.
Changed: `docs/knowledge/zayed_page_anchors.csv`, `pipeline/zayed_pages.py`, `pipeline/build_dialogue_links.py`, `docs/datasheet_DS01.md`.

## 2026-10-29 — Zayed pages from the printed contents; poet names for Bin Mitrif and Tannaf
- The owner photographed the printed contents list (pp. 457–463) of Zayed vol. 2. Every Zayed poem now has its printed start page in `docs/knowledge/zayed_page_anchors.csv` (227 rows; checked against the owner's pages 167, 279, 451). `last_page` is the page before the next entry.
- The same rows confirm the poet of all 227 Zayed poems (4 differ only in spelling; the longer name is kept).
- Bin Mitrif and Tannaf: the poet is named in the context line before the poem. 25 poems whose context line names another poet as the author now carry that poet (`POET_FIX` in `pipeline/manual_review.py`). Left with the diwan poet and flagged for the owner: MIT-0050, MIT-0111, TAN-0094, TAN-0100 (ambiguous wording).

## 2026-10-29 — owner's comments on the flagged Zayed dialogue rows
- ZAY-0078: Zayed's poem to الشيخ عبدالرحمن بن علي المبارك; no answer is printed. Stored as the addressee.
- ZAY-0105: Mohammed bin Rashid wrote first (0103), Zayed answered (0104), then he answered again: 0105 is a follow-up of 0104 (`follow_up_of_poem_id`), in the same thread.
- ZAY-0114: the poet wrote to Zayed first (0112), Zayed answered (0113), then this poem; it is a follow-up of 0113 and Zayed's 0115 answers it.
- ZAY-0108 (Zayed's answer follows on p.289) and ZAY-0156 (his answer is on the next page): the already linked answers are right; flags cleared.
- ZAY-0192: Zayed opens and Mohammed bin Rashid answers on the next page (ZAY-0193), inside the maraddah section.
- Other notes that only restated what the book or the owner said (MIT-0099, 0111, 0114, 0115, 0125, TAN-0089, 0091) are no longer flags.

## 2026-10-29 — owner's comments on mujarah families and Tannaf pairs
- ZAY-0194 → 0195 (p.414–415): the same rhyme; 0195 follows 0194 (my rough ending check said "different", the owner's reading wins).
- Mujarah families (ZAY-0202, 0206, 0217, 0220, 0225): the first printed poem is the original and each next poem follows the one printed before it (a chain, `emulates_poem_id` = the previous poem, `thread_id` = the original). The footnotes name no relation.
- ZAY-0227 (p.451) is a follow-up of ZAY-0226 (p.450, Zayed's mujarah of the 448 poem), not a mujarah of the original.
- TAN-0087 (p.141) is الكوس's answer to TAN-0086 (p.139); TAN-0096 (p.164) is الكوس's poem that Tannaf answers in TAN-0097 (the poem that left Tannaf out of the poets named). Both poets changed.
- No comment on the ten "يسندها على" poems: they stay expected-answer rows.

## 2026-10-29 — "يسندها على" poems confirmed
The owner checked the ten poems the diwan poet directs to another poet (MIT-0050, TAN-0033, 0035, 0036, 0042, 0048, 0074, 0094, 0095, 0100) and confirmed the addressee names. The answers cannot be identified in the book, so they stay as opening mushakah rows with an expected, unlinked answer (still whitelisted for the echo check).

## 2026-10-29 — exchange poems share one group and one split (ADR-0002)
The owner decided: linked exchange poems (chains included) share one `group_id` and one split; each stays its own record. `link_type` is `riwaya`, `mujarah`, `mushakah` or `maradda`. Exchange groups are never plagiarism positives. The exchange types are a link_type, not part of the DS04 gharadh taxonomy. TODO(expert): Bu Nasser to define the four types in plain Arabic.

## 2026-10-29 — reading conventions and the pre-fill examples (owner)
- Unmarked ا و ي are sākin by default; ى matches ا or ي; quotation marks are ignored; the checker flags tatweel. Recorded in ADR-0003 and `docs/conventions/reading-marking.md`.
- The 19 hand-marked rows of MIT-0016 are the first examples. Bin Mitrif also has test-split poems, so MIT-0016 stays in val, no train sheet is added, and the owner will mark about 15 rows of a train poem as the few-shot examples. The pre-fill may touch val rows; test rows stay hand-only.
- Owner: the last letter of a word is sākin by default in the Emirati dialect (unmarked or with sukūn, both correct). With that rule the checker flags 1 of the 19 MIT-0016 rows: MIT-0016_1_S, the first two letters of «لله» in اِلْحِمْدْلله. TODO(owner): slip or intended? The row was left as typed.

## 2026-10-29 — pre-fill pilot (owner)
The owner asked for the same rules to be applied to the rest of val and to a train sheet. A `train` sheet (MIT-0035, 20 hemistichs) was added; the 20 drafts wait for her review before the model touches val. Test rows stay hand-only. TODO(owner): which poems join the train sheet after the pilot.

## 2026-10-30 — scan only the owner's tashkeel; at most two patterns per poem (owner rulings)
- **Rule 1.** The scanner reads only the tashkeel the owner (or the expert) wrote in `reading`, exactly as written: no re-vocalising, no added or removed letters beyond the Expert Rules' own reference behaviour (an unmarked letter is not pronounced), no guessed linking vowel, no tanwīn guess, no dialect variants to make a line fit. A line that does not fit shows its result. A line with no reading is skipped. `reading_suggested` (LLM drafts) never reaches the gold columns; it is scanned into separate columns labelled draft (`draft_scan`, `scans.jsonl` basis `draft_llm`, `poem_analysis.jsonl` basis `llm_draft`) and gets no verdict.
- **Rule 2.** A balanced poem has at most two patterns, chosen per poem, never per line. Pattern A: every ṣadr and ʿajuz has the same 2/3 sequence. Pattern B: one sequence for every ṣadr and another for every ʿajuz. Mashṭūr: one pattern for all lines. A is chosen unless B matches more lines exactly. The poem's pattern decides the taf'īlāt division (preference: a baḥr of the 13 > derived wazn > majzūʿ / mashṭūr > innovated wazn > custom) and the meter; every valid division of each line is kept in `tafilat_options`.
- A line that departs from its poem's pattern is marked ✗ with `departs_at` (sound number, expected and found value, character span in the reading). It is **not** labelled kasr: it may be the tashkeel, which the owner reviews. Matching is exact; no ziḥāf allowance is invented. A line whose reading is incomplete (missing mark, owner re-check) is compared and shown but never votes for the pattern. A poem with fewer than 3 read lines is marked provisional.

## 2026-10-30 — spelling corrections of the book text (owner)
The owner noted missing letters in three words of MIT-0016 (owner_note, column H of the pronunciation workbook: MIT-0016_9_S, _11_S, _14_S) and asked for them to be corrected in the corpus too. They are listed, one word per row, in `src/emirati_poetry/config/text_corrections.tsv` and applied by `pipeline/text_fixes.py` (also called by `make extract`) to DS01 `original_text`, `normalised_text` and `raw_text`, and to the workbook's `original_text` when Excel has it closed. This is the owner-authorised exception to "original_text is never changed"; nothing else writes it. Gold kasr spans did not exist yet, so none is displaced.

## 2026-10-30 — poems supplied by Bu Nasser with harakat (owner)
- Bu Nasser writes a harakah only where the pronunciation could be confused; where everyone agrees he writes none. So his text is a partial reading, not a complete one. It goes in the pronunciation workbook's `reading_expert` column (source `expert_marks`, status draft, author Bu Nasser) next to the same lines, loaded by `pipeline/load_expert_marks.py`. It is never scanned and never chosen as the reading; `expert_check` compares his marks with the owner's `reading` of the same line (agree / differ / left unmarked).
- First file: ZAY-0039 (test split, 18 lines). Three lines differ in spelling from DS01 (ZAY-0039_2_A, _4_A, _6_S); DS01 was not changed. TODO(owner): which spelling is right; corrections go in `config/text_corrections.tsv`.
- TODO(Bu Nasser): his convention (an unmarked letter is the agreed default) differs from owner ruling 1 and the Expert Rules' reference scanner (an unmarked letter is not pronounced). To settle on Tuesday.

## 2026-10-30 — spelling and column placement for Bu Nasser's poems (owner)
- Spelling: the corpus (DS01 `original_text`) keeps the book's spelling; the pronunciation (`reading`, and the expert's `reading_expert`) uses his spelling. The three differences in ZAY-0039 (_2_A, _4_A, _6_S) therefore stay as they are in DS01.
- The owner completes the letters he left unmarked in her `reading` column; `reading_expert` sits directly next to `reading` in train, val and test (more poems with harakat will follow, loaded with `pipeline/load_expert_marks.py`).

## 31 Oct 2026 — more poems with harakat from Bu Nasser
`docs/aidha_masoud/` now holds a second file with 16 poems, one table each. All 16 were matched to DS01 poems by their letters
and loaded into `reading_expert` (alignment by bayt similarity, not by row number: ZAY-0044 lacks DS01 bayt 5; ZAY-0012 has one
extra row). The 14 poems not yet in the pronunciation workbook were added to the sheet of their DS01 split, so they now need the
owner's tashkeel in `reading`. Spelling differences from DS01 are listed, not applied (30 Oct decision: book spelling in the
corpus, his spelling in pronunciation). The poems sheet counters `typed`/`ok` now find their columns by name.

Owner ruling (31 Oct 2026): `original_text` stays exactly as in the book. Only if Bu Nasser's poem has MORE bayts than DS01 are the extra ones added to DS01 (from his text); nothing is ever deleted from DS01. Checked: no poem of his has extra bayts (ZAY-0044 has one fewer; ZAY-0012 has the same count with bayts 17 and 18 in swapped order, his row 18 is a variant of DS01 bayt 17 and was attached to it). Nothing added to or removed from DS01.

## 31 Oct 2026 — three Rashid bin Tannaf poems added to the pronunciation workbook (owner decision)
The owner chose to add a very small number of Tannaf poems for November, not all of them. Added, with empty `reading`, to their DS01 split sheets: TAN-0060 (val), TAN-0007 and TAN-0045 (test); 10 abyat each, standalone (no exchange link, no riwaya partner). Splits are DS01's, unchanged; no existing row was touched. This is an owner addition to the Spec3 plan (Zayed and Bin Mitrif only); they are not `phase1_use`.

## 31 Oct 2026 — gold allocation, Bu Nasser's marks in `reading`, duplicate poems deleted (owner)
- **Gold allocation for a November model** (ADR-0006): train ≈300, val ≈200, test ≈450 gold hemistichs; the poems are listed in
  `config/ds03_gold_allocation.tsv`, shown in the poems sheet as `gold_priority` (gold | reserve) and `typing_order` (1 val,
  2 train, 3 test). Splits are DS01's and unchanged. Train gets 4 Bin Tannaf poems (TAN-0012, 0046, 0064, 0065) and 1 more
  Bin Mitrif poem (MIT-0017); the three Tannaf poems added earlier today (TAN-0060 val, TAN-0007 and TAN-0045 test) stay
  reserve. Bu Nasser's nine train poems count toward the train gold (choice made to save typing).
- **Bu Nasser's marks in `reading`** (owner instruction): copied into the empty `reading` cells of all 318 lines
  (`expert_marks_to_reading.py`); `reading_expert` stays. `marks_source = bu-nasser-marks` until the owner edits a line; until
  then it is not scanned and does not vote for a poem's pattern (his unmarked letters would otherwise be dropped under ruling 1).
- **Duplicate poems deleted from DS01** (owner instruction, overriding "nothing is ever deleted" for this case): the book prints
  four Tannaf poems twice; the later printings TAN-0118, TAN-0120, TAN-0121, TAN-0122 were deleted, first printings
  (TAN-0060, 0059, 0054, 0064) kept (`pipeline/apply_duplicate_drops.py`, list in `data/manual/zz_DS01_review_duplicates.xlsx`
  so `make extract` drops them too). Ids are not renumbered. The riwāya pair TAN-0058 / KHA-0042 is a labelled variant and was kept.
  DS01 is now 503 poems (train 336, val 64, test 103). Note: a lone `م` in Tannaf text (e.g. TAN-0012_5_S, TAN-0046_6_S) is the
  clipped ما, not an OCR slip.

## 31 Oct 2026 — hand transcription, Bu Nasser, drafts in `reading`, poet-disjoint slice, Bin Mitrif context lines (owner)
- **Hand transcription has priority.** Nothing typed in `reading` is overwritten, reformatted or "fixed"; if a draft or script
  disagrees, the disagreement is listed. `prefill_reading.py fill` compared 374 typed cells with the backup: 0 changed.
- **Bu Nasser's harakat are correct unless the owner changes them.** Stored as supplied (source `expert`, status `confirmed`),
  unmarked letters kept (state `u`, check `unmarked_expert`), their `/` or `0` decided after Tuesday 3 Nov; ruling 1 (drop
  unmarked letters) applies to the owner's readings only. His lines are not scanned into 2s/3s and not exported as training rows
  until then.
- **2s and 3s guidelines may change on 3 Nov:** nothing new is built on 2s/3s, taf'īlāt or pattern layers until then.
- **Drafts in `reading`:** `reading_suggested` copied into empty `reading` cells, train and val only (train 142, val 118, test 0),
  `marks_source` = model, status `draft`, `prefilled = yes`. Unchanged pre-filled lines stay LLM drafts (never gold, never
  exported confirmed); a changed line becomes `owner-corrected`. Test is left empty on purpose.
- **Lone `م` (TAN-0012_5_S, TAN-0046_6_S) and بالارفاق، بالاشفاق، بالاسراق in TAN-0046:** left exactly as in `original_text`, not in
  `text_corrections.tsv`, no page crops.
- **Poem-level split kept; poet-disjoint slice added:** 7 test poems with 6 poets unseen in train, reported separately in every
  evaluation (ADR-0006, item 7). Deviation from the NLP proposal recorded there. With 27 poets, 6 of 16 test poets and 2 of 13
  val poets are unseen in train.
- **Missing letters:** MIT-0043_7_S جبن → جبين and MIT-0043_10_A حــا → حــلا (owner notes; `text_corrections.tsv`).
- **Poets and links from the Bin Mitrif / Tannaf context lines:** all poet names checked against the context line before each
  poem (all correct). Openers sent to a named poet whose answer is not in the book (MIT-0095, 0097, 0116, 0117, 0122) and replies
  to a poem not in the book (MIT-0096, 0100, 0107, 0108, 0109, 0126, TAN-0099) are kept in the data with
  `partner_in_book = no`. TAN-0099 is Rashid bin Tannaf's poem speaking to سالم بن محمد الجمري (pdf p.175); الجمري has no poem of
  his own in the book. Poets named only in context lines are listed in `DS01_poets.csv` with 0 poems. حمد خليفة بوشهاب and
  حمد بن خليفة بوشهاب are one poet.
- **Emirati poets only:** ZAY-0217 (Kuwait), ZAY-0221 (Bahrain) and TAN-0113 (Saudi Arabia, سعود الدوسري) moved from DS01 to the
  Khaleeji originality database, ids kept (`pipeline/add_book_poems_to_khaleeji.py`; run after `make khaleeji`).
- **Test gold trimmed to 446 lines:** MIT-0079, MIT-0115 and MIT-0107 (untyped, 88 lines) moved to reserve after the three unseen-poet poems were added; nothing typed or from Bu Nasser was demoted.

## 31 Oct 2026 (evening): style rules for the test pre-fill, shadda, test drafts

- **Test pre-fill reversal.** The earlier ruling "test stays empty so test gold is not built from LLM drafts" is replaced. After the owner finished and
  checked every train and val row, the owner asked for the test sheet to be pre-filled in their style. Test drafts are drafts: marks_source = model
  name, prefilled = yes, status draft, never gold or confirmed until the owner changes or confirms them. Bu Nasser's 124 test lines stay untouched.
  Not started yet: it waits for the owner's decision after the blind check below.
- **Added rules (apply in connected speech).** A: sun-letter lam is not pronounced, the sun letter is doubled and the first copy joins the previous
  word as sākin. B: moon lam stays sākin and joins the previous word, the hamza of ال drops. C: a word-final alif that is not pronounced is dropped
  (also after plural waw). D: a long vowel at a word end drops before a sākin at the start of the next word, then A applies if a sun letter follows.
  E: hidden alif is written. F: shadda is ALWAYS written as two letters (first sākin, second with its vowel); the shadda mark is never written in drafts.
- **Replaced / changed.** Rule 6 (doubling) is replaced by F, which also covers printed shadda and sun-letter assimilation. Unsure marks are never left
  unmarked (ruling 1 drops an unmarked letter): write the best guess and list line and letter in flags.csv. The kasra-on-first-letter rule is limited to
  particles and prefixes (وِ لِ بِ سِ) and verb prefixes (تِ يِ نِ); elsewhere follow the owner's lines and flag. Joins only per A, B, D and the
  particles she joins repeatedly. Rule 10 (ى) conflicts with README rule 8 and waits for the owner's decision; ك after fatha to kasra waits for the
  owner's decision (9 cases listed).
- **Shadda.** Lines typed before this ruling that still contain a shadda stay as typed (listed in data/ds03/analysis/shadda_lines.csv). The training
  export (`split_shadda` in ds03_sync.py) normalises any shadda to the split form. README rule 4 and the encoding sheet were updated.
- **Statuses.** The owner corrected and added harakat to Bu Nasser's train and val lines, so those 194 lines are the owner's (marks_source
  owner-corrected, confirmed). All other owner-typed or corrected train and val lines are confirmed (556 owner readings). 76 unchanged LLM drafts
  (train 23, val 53) stay llm-fewshot / draft.
- **Text fixes** (owner_note): 13 word rows added to text_corrections.tsv (missing or swapped letters in MIT-0035, MIT-0017, MIT-0063, MIT-0084, TAN-0064).
- **ى (31 Oct 2026, later).** The owner's choice: the alef maqsura stays ى as the book prints it (README rule 8 changed; it is a sākin madd letter
  as before). Lines typed with ا for a book ى stay as typed. ك after fatha: not decided yet; drafts follow the owner's lines and flag each case.

## 31 Oct 2026 (night): drafting method and first test drafts
- Decisions: the owner's typed lines win over rules A-D (possible, not obligatory). New rules: a line never starts with a sākin (add اِ); linking kasra on a
  word's last letter only where the owner's lines show it. ى stays ى (above). Join automatically only at >=80%: measured on the 556 confirmed lines the
  share joined is و 96%, م 40%, لا 27%, في 26%, من 9%, له 10%, لي 8%; so only و (and ف) are joined, the others stay apart and are flagged.
- Method: lexicon lookup (>=2 occurrences, >=60% the same form) -> model with similar lines -> rules. Blind check, whole poem removed from the lexicon:
  ZAY-0182 33% of words agree (lexicon 42%, hint 67%, few-shot 30%, rules 11%); MIT-0084 41% (lexicon 83%, few-shot 21%, hint 29%, rules 27%); 0 of 54 lines
  identical. Below the 60% bar: the owner may type test herself.
- First test drafts: ZAY-0004 and MIT-0025 (40 lines, drafts, `llm-fewshot:claude-sonnet-5-5`). The rest of test stays empty until the owner has corrected these and the
  agreement is rerun.

## 31 Oct 2026 (late): test filled with drafts; everything in train and val confirmed
- Owner: "learn from my corrections and patterns and maybe rules and fill the test; I will confirm it myself afterwards. The status for everything in val and train is CONFIRMED."
  Done: the 76 unchanged model drafts in train (23) and val (53) are now confirmed (the owner's decision), so train+val = 632 confirmed owner readings.
- All 534 empty test lines were drafted by `pipeline/ds03_charmodel.py fill-test`: owner lexicon (487 words) first, otherwise a letter-level back-off model trained only on
  the owner's confirmed readings (1,843 words), rules for the line start (اِ before a sākin) and joining standalone و/ف. They are DRAFTS: marks_source
  `llm-fewshot:lexicon-charmodel` (the prefix is what the sync tooling keys on; no LLM wrote these words), prefilled yes, status draft. The 40 lines drafted earlier by the model
  and Bu Nasser's 124 lines were left alone. Test now: 124 Bu Nasser (confirmed), 574 drafts. Held-out check of this method: mean character similarity 0.86 / 0.84 on ZAY-0182 / MIT-0084, 0 of 54 lines identical.
  Flags (final ك, whose ruling is still open): data/ds03/lexicon/flags_test_all.csv; per-word source: sources_test_all.csv.

## 1 Nov 2026: poem-level adaptation of test drafts, owner notes in test
- Owner: while correcting a test poem, learn the poem's way of writing from the corrected lines and apply it to the rest of that poem; read the owner notes.
  Done for MIT-0115 (9 lines corrected): `pipeline/ds03_charmodel.py adapt MIT-0115 --write` re-drafted only the 21 lines she had not touched (reading == reading_suggested),
  using her corrected lines in that poem (weight 15) plus all her other corrected lines, the printed marks of the book text as a feature, and the rhyme as she wrote it
  (sadr ends ـُوْدِيْ, ʿajuz ends ـُوْدَهْ). marks_source `llm-fewshot:lexicon-charmodel+poem-adapt`, draft. Lines she changed are never rewritten.
- Notes applied (standing instruction: fix missing letters in the corpus): 21 word-level fixes in MIT-0025, 0040, 0042, 0079, 0106, 0107 (text_corrections.tsv; the workbook
  pass now takes several fixes per hemistich and matches whole words). MIT-0115_3: a word printed at the start of the ʿajuz belongs at the end of the sadr; moved
  (`@moveto:` row; the poem's raw_text gap moved with it). Two fixes in MIT-0079_5_S were first inserted at the wrong position and repaired the same day.
- Not changed, waiting for the owner: MIT-0107_1 note (the first bayt is a poem by another poet, only one bayt of his in the book, Bin Mitrif's reply follows).
- **MIT-0107 (1 Nov 2026, owner):** the first bayt is the other poet's (Muhammad bin Salem al-Dhahiri); the poem stays whole in the corpus. DS01_dialogue_links now has
  partner_in_book = partial and a new column partner_bayts_in_poem = 1 for it (`PARTNER_BAYT_INSIDE` in manual_review.py). His poem is still not in the book as a poem.
- All owner text corrections (36 lines, plus the MIT-0115 word move) were checked in DS01 (hemistichs, normalised text, poem raw_text), the DS01 export, DS12, DS03 exports and the workbook; a re-run of
  text_fixes.py on an old DS01 backup reproduces the current corpus exactly (so `make extract` keeps them).
- **ZAY-0048 (1 Nov 2026, owner):** keep Bu Nasser's harakat and fill the letters he left unmarked from the patterns (`pipeline/ds03_fill_expert.py ZAY-0048 --write`).
  His marks are all kept; reading_expert is untouched. 74 marks were added in 16 lines (letters in state u, a shadda without a vowel, the lam of ال, a word-initial و or ي). The lines are
  now marks_source `bu-nasser-marks+model-fill`, status draft until the owner confirms (they are no longer only his text). Lines the owner corrected elsewhere were not touched.

## 2 Nov 2026: empty bayts deleted, more owner notes
- Owner: "delete all empty bayts". `pipeline/drop_empty_bayts.py` removed the two bayts that held only stray diacritics: MIT-0119 bayt 4 and MIT-0095 bayt 16 (DS01: 7,305 bayts, 14,584 hemistichs).
  Later bayts of those poems moved down by one in DS01 and in the workbook (a line keeps its reading, notes and status); the extraction now skips letterless bayts too. KHA-0038_6_A (the label "الرد:" of
  a recitation, one empty hemistich) was left as the owner transcribed it.
- Four more missing-letter notes applied to the corpus: MIT-0115_14_S (والملا), MIT-0119_4_A (حلا), MIT-0119_5_A (فلا, تجبره), using the new bayt numbers.
- ZAY-0048_7_A and 7_S: the owner had already typed their own forms in the sheet; they were not touched (hand transcription has priority). The forms she sent in chat differ in spelling
  from the sheet (see the owner report), so the sheet stays as typed until she says which one she wants.
- **ZAY-0048_7_S / 7_A (2 Nov 2026, owner):** the forms she typed in chat are applied in the workbook (one word each: the doubled-lam word and the word ending in ي); original text of 7_A got its missing final ي
  (Bu Nasser's spelling and her reading both have it). Datasets regenerated (DS01 export, DS12, DS03 tables and exports).
- Similar issues searched (Bu Nasser's spelling vs the book text, all 318 of his lines): most differences are phonetic or dialect spellings, not typos. Only the 7_A case was a clear missing letter. Candidates left for the owner (substituted letters,
  not missing ones): ZAY-0034_10_A, ZAY-0048_1_S, ZAY-0048_1_A, ZAY-0058_6_S.
- **2 Nov 2026 (owner):** the four substituted-letter candidates (ZAY-0034_10_A, ZAY-0048_1_S, ZAY-0048_1_A, ZAY-0058_6_S) stay as the book prints them. All test lines the owner
  corrected (marks_source owner-corrected, 326 lines) are confirmed; test drafts she did not change (248 model drafts, 14 ZAY-0048 fill lines) stay draft until she confirms them.

## 2 Nov 2026 (night): DS03 annotation finished; Bu Nasser's permission
- Bu Nasser gave the owner permission to complete the harakat of his lines (he notes that poets and diwan writers do not have the bandwidth to write every
  harakah by hand, which is what this work supplies). The 108 test lines she completed are now hers: marks_source owner-corrected, confirmed; his own text stays in
  reading_expert (source expert_marks) for comparison. 230 more test lines she corrected were confirmed. DS03: 1,296 confirmed readings.
- Still open (listed in data/ds03/analysis/final_review_list.xlsx): 32 drafts she did not change, 4 lines with a letter without a mark, 2 lines with ، or ؟, 119 lines
  still written with a shadda mark (the training export splits them).

## 3 Nov 2026: DS03 review closed; general patterns; the scan on every confirmed line
- The owner reviewed the 32 drafts (my_review column of data/ds03/analysis/final_review_list.xlsx): 18 corrected (now owner-corrected), 14
  confirmed as drafted. All 1,328 DS03 readings are confirmed. Still open: ZAY-0045_8_A, ZAY-0040_11_A, ZAY-0034_5_S (one letter with no
  mark each) and ZAY-0006_4_A, ZAY-0002_4_S (، and ؟ in the reading).
- Her reading rules of 2 Nov and the patterns measured in her lines are recorded as GENERAL PATTERNS, not rules (owner: what best suits the
  structure of the poem decides; breaking them is expected). docs/conventions/reading-marking.md (P1-P19) and the README sheet. No checker
  flags a line for not following one.
- At her request the /0 -> 2s and 3s -> taf'ilat scan was run on every confirmed line before the 3 Nov guideline update; it will be rerun
  if the guidelines change. A line that departs from its poem's pattern now gets its own division closest to the poem's (marked
  "line's own cut"), and a `fit_hint` column: the single letter change, if any, that would make it fit. The hint is never applied.
- Open question for the expert: 32 of the 99 custom blueprints are exactly a named meter one final 3 short (17 السريع, 15 اللعبوني).
  The Expert Rules name no such ending, so they stay custom (no ziḥāf allowance is invented).

## 3 Nov 2026 (later): book meters, licences, pattern B, re-check colouring (owner accepted all, with sources)
- Meter table: الردح (مستفعلن مستفعلن فاع, book S1:2643) and السجع (فاعلاتن فاعلاتن فاع, S1:2722) added with source "book S1,
  awaiting the expert"; فاع (2) is a closing template only. Expert Rules meters are unchanged and still win on conflict.
  الونة (S1:2665) and السامر (S1:~2750) are the same sequences as existing rows, so no new rows.
- Licences (رخص), applied to the /0 string as allowed alternatives, never to the reading: two sukūns, the second voiced
  (S1:2586; Expert Rules 4.1(6)); khazm, a linking و/ف at the hemistich start (S1:2594); tanwin for the meter on a word-final
  consonant (S1:2579; Expert Rules 4.1(3)); the ḍarb may change between lines (S1:2694, poem-wide). Each fitting line records
  which licence it used (licences_used).
- Pattern B is as valid as A (owner): no extra cost; chosen when the sadr lines and the ajuz lines each agree on a different
  sequence that explains more lines than one pattern.
- Result: 918 of 1,328 lines fit (was 539); 44 poems A, 14 B; 33 poems now named الردح / السجع. 410 lines are coloured in the
  workbook with `recheck_why` beside `reading`; `pattern_khalil` beside `khalil_seq` compares her /0 with the poem's.

## 2026-11-03 — Bu Nasser (meeting and course notes): Khalīlī scanning, R1/R2, one consistency rule
Full text: `docs/knowledge/EXPERT_RULES_v3.md` (Expert Rules v3.1). Decision record: `docs/decisions/0007-khalili-asbab-template-scanning.md`.
Source of the notes: BN-NOTES-2026-11 («قضايا الوزن في الشعر النبطي», cited by title only; registered in RIGHTS.md). PDF: `docs/aidha_masoud/ملزمة بحور وأوزان الشعر النبطي 2026- عيضه بن مسعود_261016_214015.pdf`; text version: `docs/knowledge/BN_NOTES_2026-11_nabati_wazn.md`.
- **R1:** at most two moving letters (mutaḥarrik) in a row; `///` never occurs in a shaṭr, counted across word boundaries.
- **R2:** two sākins meet only at the end of a word or the end of a shaṭr (wording confirmed by the owner on 3 Nov 2026). A violation is a
  flag for the owner, never an edit of the reading. **F1:** a shaṭr ending on a moving letter is flagged too (ishbāʿ is written, never added).
- **Removed labels:** مفاعي (use فعولن) and مستف (use فاعل). They have the same rhythm as the label that replaces them and were only
  introduced to make the written taf'īlāt look tidier. The validator rejects both.
- **Consistency:** every ṣadr is checked against the poem's other ṣadrs and every ʿajuz against its other ʿajuz. Pattern A/B is removed.
  A mashṭūr poem is one class.
- **Dropped:** the 2s and 3s, the divider rules and group exclusivity (the expert does not prefer them). Scanning is now letter states →
  Khalīlī `/` `0` string → R1/R2/F1 → asbāb and awtād of the notes → baḥr templates. The old 2/3 code moves to `legacy/`.
- **Names and forms:** الشيباني is مفاعيلن ×3; المنكوس is الهلالي التام with two rhymes (decided by rhyme structure, not by a template);
  bayt forms مثلوث and مربوع exist; poem rhyme structures مهملة / مضمومة / تغرودة.
- **Effect on the 3 Nov (earlier) entries:** the book meters, licences and pattern-B choice recorded above were built on the 2/3 layer. They
  stay on record as history; they no longer drive the scan. Whether the licences have a place in the new method is for the expert (v3 §13 Q4).

## 3 Nov 2026 (night): licences allowed; earlier rules stay valid; one methodology file (owner)
- **The book licences and السجع are allowed** (second of two sūkūns voiced; tanwīn on a word-final consonant; khazm; ḍarb change; السجع as a meter). They stay outside v3: Bu Nasser has not ruled, and one plain-Arabic question per licence goes into the brief. A line that fits through one is سليم and records the licence in `licences_used`. Two numbers are reported: strict fit (v3 only) and fit with licences (the earlier 918 of 1,328 is kept in summary.md for comparison). This replaces the "pending / review" handling proposed earlier the same day.
- **الردح is in v3** (§8.2 rows 7a–c, الممدود فا/فاع and الواقف) and goes into the baḥr library as a v3 form.
- **The owner's earlier rules stay valid:** the reading rules 1–11, the general patterns P1–P19 (tendencies, never flagged), and the rules from the books (rhyme, forms, exchange poems, fields). They are merged into `docs/knowledge/METHODOLOGY.md` (§3, §10–§12); the old guides moved to `docs/archive/` with verse text removed (originals in `data/backup/`).
- `docs/prompts/Emirati_Poetry_Skills_Master_Prompt.md` is replaced by v2.6 (old copy in `data/backup/`).

## 3 Nov 2026 (night, later): owner's answers to the questions for Bu Nasser (v3 §13) — Expert Rules v3.2
- **Q1:** no taf'īlah is dropped. Forms with the same rhythm stay separate and are told apart by the tashkeel: فاعلا is pronounced fāʿilā (madd alif), not fāʿilun. Same for مستفعْ vs فعْلان.
- **Q2:** the ع of مستفْع is sākin; `//00` is "وتد مجموع + ساكن".
- **Q3:** التغرودة / الحدا / الونّة and «مثناية»: deferred to another phase (TODO(expert) stays).
- **Q4–Q11:** accepted as the defaults written in v3 §13: listed shaṭr-end forms only (a mix of forms of one baḥr is `review`, not كسر); الشيباني ×3; F1 for a final moving letter; مثلوث/مربوع part-with-part; standard rhyme-letter definitions; the five book allowances allowed; the sixth basic taf'īlah is label only; the 32 "one short" blueprints are accepted as forms of their meter.
- Recorded in EXPERT_RULES_v3.md (now 3.2, changelog at the top) and METHODOLOGY.md §7 and §13.

## 4 Nov 2026 — owner: the two-sākin fold comes before the reference; primary taf'īlāt first; the 1,328 readings stay as written
- The re-scan of 3 Nov (477 strict / 719 with licences) was low because the owner's readings are phonetic: a word ending in two
  sākins (`/00`) is heard by the meter as `/0/` (licence two_sukun, S1:2586). Applied only line-by-line, the same foot split into
  several strings and no string won the class vote (35 of 116 classes had a majority). Decision: the fold is applied before the
  class reference is chosen; `khalili` stays the raw string, `khalili_metrical` the folded one; strict = no fold needed.
  Result (rescan_2026-11-04): 431 strict / 779 with licences; 81 of 116 classes with a majority; custom poems 17 → 9.
- Among library forms sharing one string, the form built of basic taf'īlāt is preferred (مستفعلن فاعلاتن فاعلن فعولن مفاعيلن).
- The readings are not rewritten; the owner checks the 221 flagged places in `reading_checks_2026-11-03.xlsx`.
- Trials are logged in `docs/experiments/EXPERIMENT_LOG.md` (T0–T8).
- A third reviewer's readings for 102 train lines are in `data/ds03/owner/train_second_eye.xlsx` (column `reading_expert` of a
  copy; the copy also lost 141 of Bu Nasser's train cells, so it must never be pulled over the owner's workbook). Compared in
  `second_eye_train_2026-11-04.xlsx`; not imported; the owner decides line by line.
- For Bu Nasser: which zihāf is allowed mid-line in Nabati (trial T5 would add ≈150 lines).

## 4 Nov 2026 (afternoon) — owner: accepted readings merged; anchors are the reference; learned rule proposed
- Merged into `reading` (owner's instruction; backups `data/backup/*_before_merge_20261104_130244*`): 216 lines. Priority: the
  owner's edits in the anchors sheet (17) > the rules proposal (125, all accepted, one cell edited by the owner) > the third
  reviewer's train column (74; 26 overlaps lost to the rules file as instructed; rules A–F applied to 5 of them). `marks_source`
  records the origin (`owner-anchor-2026-11-04`, `owner-rules-2026-11-04`, `reviewer-accepted-2026-11-04`).
  4 reviewer lines carry an unmarked consonant (TAN-0064_9_S, TAN-0064_11_A, MIT-0017_5_S, TAN-0065_1_S): the engine drops the
  letter; the owner marks them.
- `DS03_reference_anchors.xlsx` (first, middle, last bayt per poem) is now read by the engine: a class with an owner anchor takes
  it as reference (several strings allowed, e.g. two ḍarb forms); the vote stays as a check. 8 classes in 4 poems so far; all 8
  agree with the vote. The engine's suggestion columns were refreshed and the readings of untouched rows updated (55).
- Learned from the owner's anchor edits (8 of 8 cases kasra): the second of two adjacent sākins mid-line takes a kasra, inside a
  word or at a word junction. Proposed, not applied: `DS03_learned_rule_proposal.xlsx` (551 lines; 295 would then equal their
  reference without any licence).
- Numbers after the merge (rescan_2026-11-04): 436 strict / 781 with licences; flagged 199; custom poems 9.

## 4 Nov 2026 (evening) — owner: the learned kasra rule applied everywhere; article lām sākin
- `DS03_learned_rule_proposal.xlsx`: all 551 rows accepted («اقبل»); applied by script to `reading` (backups
  `*_before_learned_20261104_131551*`, `marks_source` = owner-learned-rule-2026-11-04). Rule now in force for the owner's
  writing: the second of two adjacent sākins mid-line takes a kasra (inside a word or at a junction; never at the line end).
  Result: 733 strict / 808 with licences (two_sukun now used in 3 lines only); flagged 141; 85 of 116 classes with a majority.
- Owner's note on MIT-0016_10_A («عدلت اللام الثانية – تعلم هالشي»): the lām of the article, after the alif is dropped, is sākin
  (لِمِطَر ← لْمِطَر). Candidates found by comparing with the book word (starts with ال) → `DS03_article_lam_proposal.xlsx`, proposals only.
- The anchors book was refreshed: readings updated, and the owner's empty cells filled by the engine only where the line equals a
  listed template with no licence (green cells, column «مصدر التعبئة»); the owner reviews them.

## 4 Nov 2026 (night) — Asma: meter-guided harakāt proposals; the 43 approved
- Asma's idea: with the class reference known (anchor or template), a non-fitting line is often one or two harakāt away;
  `pipeline/meter_hints.py` proposes the smallest harakāt change (sukūn→kasra, vowel→sukūn, a missing madd as a hint only; 3+ edits =
  no proposal). 43 lines qualified (39 one edit, 4 two edits); Asma approved all 43 → written with `marks_source` =
  meter-guided-2026-11-04 (backups `*_before_meter_*`). The datasheet must count meter-guided lines separately.
  Result: 776 strict / 851 with licences.
- The remaining non-fitting lines are structural: 170 fit only at the zihāf level (a sabab heard as one moving letter) — question
  for Bu Nasser, list in `data/reports/rescan_2026-11-04/zihaf_candidates_2026-11-04.xlsx`; 230 differ by a madd letter (length ±1/±2);
  167 belong to poems with no template or anchor yet; 141 carry a flag.

## 4 Nov 2026 (late) — Asma: apply the zihāf rules (video source) to the 170 zihāf-level lines
- The zihāf table (file in docs/knowledge, cite as "the zihāf rules") is now a layer of the engine (METHODOLOGY §11.2,
  `config/zihaf_v1.json`, `wazn/zihaf.py`): خبن of مستفعلن anywhere, قبض of مفاعيلن in the ḥashw, كف of فاعلاتن, the خبب
  variants; the watad is never touched; a zihāf in the last foot is `review: zihaf_at_end`.
- Outcome on the 170 candidates: 14 become سليم بزحاف (خبن 11, كف 3), 10 carry R1/R2 flags, **146 stay kasr candidates**: they are
  the watad shift (مستفعلن ⇄ فاعلاتن inside a foot), which these rules reject. Headline now: 776 strict / 851 with licences /
  865 with licences + zihāf. The watad-shift question remains for Bu Nasser (list: zihaf_candidates_2026-11-04.xlsx).

## 4 Nov 2026 (night) — Asma's 19 anchor-sheet edits applied; learned candidates
- 19 readings edited by Asma in the anchors sheet written to the golden workbook (`marks_source` owner-anchor-2026-11-04b).
- Patterns seen: word-final doubled consonant (كَمْ→كَمْمِ ×3, عَدْ→عَدْدِ, بَرْ→بَرْرِ, حِبْ→حِبْبِ, حَيْ→حَيْيِ); فَعْل→فَعِل (حِفِظْ, عِشِبْ, كَسِرْ);
  article lām sākin (already proposed on 31 lines); the rest are line-specific (elisions, a word re-split).
- Candidates for other rows only where the change makes a non-fitting line fit its reference: 11 → `DS03_learned2_proposal.xlsx` (9 doubled-final, 2 فَعِل). Proposals only.

## 4 Nov 2026 (night) — article lām
- Asma: of the 31 article-lām candidates the 19 that currently fit stay as they are; the other 12 applied (marks_source owner-article-lam-2026-11-04, backups *_before_lam_*).

## 4 Nov 2026 (night) — learned candidates accepted
- Asma accepted the 11 doubled-final / فَعِل candidates (DS03_learned2_proposal.xlsx). Before writing, the whole corpus was re-scanned with and without them: no line that fitted stopped fitting. marks_source owner-learned2-2026-11-04; backups *_before_learned2_*. Result: 803 strict / 875 with licences.

## 4 Nov 2026 (late evening) — Asma's 6 anchor edits; junction patterns learned and applied (45 lines)
- 6 readings edited by Asma written to the golden workbook (owner-anchor-2026-11-04c).
- Learned (`pipeline/learn_from_anchors3.py`): J1 a one-letter particle (ب، و، ل، ف) loses its vowel and leans on the previous word,
  whose last letter takes a kasra; J2 alif al-waṣl after a sākin drops and its vowel moves back; J3 alif al-waṣl after a vowel drops;
  J4 the conjunction و merges as a madd. Asked by Asma to apply directly ("save me time"): applied only where the change makes a
  non-fitting line fit (45 of 192 candidates: J3 20, J2 10, J1 10, J4 5), with a whole-corpus check that no fitting line stopped fitting.
  marks_source owner-learned3-2026-11-04; review file `DS03_learned3_applied_2026-11-04.xlsx`; backups `*_before_learn3_*`.

## 4 Nov 2026 (night, round 4) — 38 anchor edits, 123 anchor rows, epigraph bayt excluded, junction patterns round 4
- 38 readings edited by Asma in the anchors sheet → golden workbook (owner-anchor-2026-11-04d). Her taf'īlāt now anchor 123 rows.
- Asma's note on MIT-0107 bayt 1: not by the poet (a lone bayt printed above the poem, different meter) → excluded from the poem's
  meter via `src/emirati_poetry/config/bayt_exclusions.tsv` (read by `ds03_scan_v3.load_exclusions`; the reading stays in the
  workbook, the line is not scanned). Open for DS01: whether the bayt should be detached from the poem text (Asma decides).
- Learned from the 38 (`pipeline/learn_from_anchors4.py`): doubled final (word list from her edits), junction vowel shift in both
  directions, final madd يْ/وْ + kasra before a sākin, lone فْ/وْ → فِ/وِ, أْأَ → اْ, waṣl-alif drops, line-initial اِ, unmarked alif,
  يَاْ → يَ. Applied by her instruction where a change makes a non-fitting line fit, ≤ 2 edits per line, with the whole-corpus
  no-regression check: 37 lines (marks_source owner-learned4-2026-11-04; review file `DS03_learned4_applied_2026-11-04.xlsx`).
- Result: 910 strict / 990 with licences / 1,015 with zihāf of 1,326 scanned (76.5%); flagged 79; kasr candidates 232.
- ZAY-0006 (Asma's question, two templates): after the fixes the ṣadr majority is مستفعلن مستفعلن فاع (5 of 9 strict, 8 of 9 with
  licences) and the ʿajuz majority is فعولن فعولن فاعلاتن (6 of 9). The two classes carry different templates; that is allowed
  (the class reference is per class). Her anchor rows list both for each class; recommendation: keep the majority as the anchor
  per class and let the minority rows be judged against it.

## 4 Nov 2026 (night) — poem-level balancing applied (Asma's method)
- Asma: "come up with a method for the poems' balance … look into the corrected pronunciations, the methods and licences, the rules and
  the whole ṣadrs and the whole ʿajuz, suggest a correction to the pronunciations and actually correct them". Implemented as
  `pipeline/balance_poems.py` (METHODOLOGY §11.3): reference per class = her anchors, else the vote over all the class's lines;
  a class with no listed template gets an elected template (reported, not written); for each non-fitting line a search (≤ 3 moves,
  cost ≤ 4) over moves she herself made this week - sukūn→kasra, vowel→sukūn, a mark on a silent letter, the learned junction patterns,
  a madd heard short, فِ→فِيْ, a final consonant doubled with a kasra. No other letter is ever invented (the "vowel heard long" move was
  tried and removed: it fabricated letters). Smallest cost wins, strict before licence before zihāf; the poem is re-scanned with all its
  corrections and any correction that breaks a fitting line is dropped; whole-corpus no-regression asserted before writing.
- Applied: 215 lines (marks_source owner-balance-2026-11-04; review `DS03_balance_2026-11-04.xlsx`, sheets التصحيحات / غير موافق بعد /
  قوالب مقترحة; backups `*_before_balance_*`). Elected template: ZAY-0059 ʿajuz مستفعلن مستفعل (5 of 10 lines reach it).
- Result: **1,041 strict / 1,180 with licences / 1,230 with zihāf of 1,326 (92.8%)**; left: 74 kasr candidates + 22 flagged
  (R1 11, R2 9, F1 1, R1+R2 1); 22 poems fully clean; the 9 poems without a baḥr name unchanged (their lines are the bulk of what is left:
  ZAY-0149 12, TAN-0045 9, ZAY-0198 7, ZAY-0136 5, …).
- Datasheet note: lines whose reading was adjusted with the meter as a hint are counted by marks_source (meter-guided, learned*, balance).

## 4 Nov 2026 (night) — poem balance instead of cancelling a poem
- Asma: give each poem the actual size of its error (lines and bayts with a break) rather than dropping it. Implemented as
  `poem.balance` (METHODOLOGY §11.4) in the engine, the tables and the export. Current: balanced 23, minor 22, partial 11, weak 2
  (TAN-0045 55 %, ZAY-0149 50 %); clean bayts 575 of 663 (86.7 %).

## 6 Nov 2026 — Bu Nasser session (Asma's notes of the session, 10 points) `[BN-R 6 Nov 2026]`
Question asked: Asma went through the DS03-v3 method, the taf'īlāt list, the zihāf layer and the unnamed poems with Bu Nasser.
Rulings and what changed:
1. **Notation.** Beside `/` `0` the notes' second way is used for display: ب = a moving letter, – = a moving letter followed by a sākin (`/0`),
   `|` between taf'īlāt; a sākin left alone (the second of two) is written 0, e.g. a word ending in two sākins at the shaṭr end = `ب – 0`.
   Changed: `wazn/notation.py`; `khalili_syllabic` per line in `scans.jsonl` and the review workbook; `reference_*_syllabic` per class in
   `poem_labels.csv` / `poems_master.jsonl`; every taf'īlah in `tafilat_v3.json` carries its `syllabic`. The `/0` string stays the identity.
   The buḥūr are not mapped to the notation yet (Asma: not a priority).
2. **The first letter of a shaṭr is always moving.** Changed: hard check **R3** (`phonotactics.py`), a flag for the owner like R1/R2/F1,
   never an edit. 13 lines carry it today (11 were kasr candidates, 2 already had R2); each starts on an unmarked or sākin letter.
3. **No two sākins meet mid-word or mid-shaṭr.** This is the ground of the two-sākin fold (§11.1): a word-final `/00` inside the shaṭr is
   heard with the second sākin moving. No code change; the fold stays, strict and with-fold numbers both stay reported. Two sākins
   meeting *across* words stay an R2 flag (the owner writes the helping vowel if it is pronounced).
4. **A sākin left alone at the shaṭr end** (`– 0`) is allowed and is a strong hint that the last taf'īlah ends in ان or ات. Changed: every
   library form now has a مذال twin (form id `<id>+`) whose last foot carries the extra sākin (مستفعلن → مستفعلان, فاعلاتن → فاعلاتان,
   فعولن → فعولات, فاعل → فعلان, مستفعل → مفعولات, فا → فاع); a form and its twin are one baḥr. Effect: MIT-0042 is named اللعبوني
   (فاعلاتن فاعلاتن فاعلان); 19 lines get their labels from a form instead of the free division.
5. **Prosodic writing and division.** Go for the primary taf'īlah first; between two fitting divisions take the longer form most of the
   time (فاعلاتن over فاعلن, مفاعيلن over فعولن), not always. The engine already divides a custom pattern this way (fewest non-basic
   feet, then fewest feet); a matched baḥr form always wins over the free division (see 10 and MIT-0090 below). No code change.
6. **Decide the pattern only after the whole poem**: ṣadrs consistent with ṣadrs, ʿajuz with ʿajuz. Confirms the 3 Nov method (§9 S5).
7. **The zihāf layer.** Bu Nasser does not agree with the zihāf rules of the video source (they add a layer of complexity). Decision
   pending with Asma (see the 6 Nov note in the session log). Changed: a switch `engine.ZIHAF_LAYER` (and the `zihaf_layer` argument);
   when off, a line that fits only through a zihāf is a kasr candidate and the zihāf is kept on record as `zihaf_candidate`. Default
   still on until Asma decides. Numbers if off: 1,181 سليم instead of 1,231 (50 lines: خبن 33, كف 12, طي 9, قبض 2); 18 poems change band.
8. **A poem by a prominent poet can carry a kasr**; competitions do not tolerate it and judge it harshly. Supports §11.4: the engine
   reports the size of the error and never excuses it; a band is a label of the data, not of the poet.
9. **Cancelled labels** (covered by another): مستف → فاعل and مفاعي → فعولن (already removed 3 Nov) and now **فاعلا → فاعلن**.
   Changed: `tafilat_v3.json` (version 3.3; 21 forms), `tafilat.resolve_label` no longer emits فاعلا, the tests, METHODOLOGY §7 and §13 Q1,
   the skill. The anchors sheet still carries one مفاعي label on the excluded line MIT-0107_1_S (Asma's cell; the row is skipped).
10. **MIT-0063 is بحر الونة النبطي** with complexities not covered yet. Changed: `config/poem_bahr_rulings.tsv` (`bahr_expert` beside
    the engine's name); mapping in `docs/experiments/2026-11-06_MIT-0063_wanna_map.md` with three questions for him (Q-a to Q-c).
Also at the session (Asma's column-M note on the anchors sheet): **MIT-0090 is الهجيني «مستفعلن فاعل مستفعلن»**. The ṣadr string is
مستفعلن فاعلن مستفعلان and the ʿajuz مستفعلن فاعل مستفعلان: forms 5c / 5d added (with their مذال twins); the poem is now named
الهجيني by the engine. One line (MIT-0090_11_S) that fitted through كف of فاعلاتن under the old division is a kasr candidate under
the الهجيني division.
Open for Bu Nasser after this session: the zihāf layer (7), the watad shift (146 lines), MIT-0063 Q-a to Q-c, the ṭārūq name of the
three-foot الهجيني, the 7 poems still without a name (MIT-0055, MIT-0063, TAN-0045, ZAY-0034, ZAY-0136, ZAY-0149, ZAY-0198).

## 6 Nov 2026 — Asma's anchor-sheet edits since the last refresh
- One reading edited (MIT-0090_7_A, a word re-split) → golden workbook, `marks_source` owner-anchor-2026-11-06, backup
  `prosodic_emirati_pronunciationbefore_anchor6_20261106_131409.xlsx`. The line is still a kasr candidate: it is one sabab longer than
  the ʿajuz class (مستفعلن مستفعل مستفعلان against مستفعلن فاعل مستفعلان).
- One taf'īlāt cell filled (MIT-0079_16_S = the engine's division). ZAY-0006 (her note: two templates): answered 4 Nov; the poem is now
  balanced, 18 of 18 lines, ṣadr مستفعلن مستفعلن فاع and ʿajuz فعولن فعولن فاعلاتن.
- Result after pull → scan → export: **1,042 strict / 1,182 with licences / 1,231 with zihāf of 1,326**; kasr candidates 62, flagged 33
  (R1 17, R2 10, R3 13, F1 1, some lines carry two); bands unchanged (23 / 22 / 11 / 2). Tables backed up to
  `data/backup/ds03_tables_before_bnr6_20261106_131409/`.

## 9 Nov 2026 — Asma's fixes and clarifications after the 6 Nov session
1. **The separator is essential** (Bu Nasser, relayed by Asma): prosodic writing always separates the feet, in the `/0` writing and in the
   ب – 0 writing. Changed: every line and every class reference now carries both writings divided (`khalili_divided`, `khalili_syllabic`,
   `references_divided`, `references_syllabic`), with `division.origin` and `division.complete`; the validator, `division_check` per poem and
   the re-scan summary count lines missing a separator (1,326 of 1,326 complete). METHODOLOGY §4; `wazn/notation.py`, `engine._division`.
2. **The long-over-short preference is explicit** (her reading of rule 5): the pairs فاعلاتن > فاعلن and مفاعيلن > فعولن are data
   (`tafilat_v3.json: prefer_longer`); the free division tries the longer foot first and falls back to the shorter; a listed form and her
   anchors still win. The third pair, فاعلا → فاعلن, is a removed label. METHODOLOGY §7; `tafilat.division_key`, `match.segment`.
3. **Terms:** "meter" and "baḥr" are one word; one English term per concept, for a non-Arabic-speaking reader. METHODOLOGY §2 is now a
   glossary; the spelling is "meter" everywhere; AGENTS.md and the skill point to it.
4. **فعولا / فعولات:** the docstring of `notation.py` listed فعولات (the twin of فعولن) and the line wrapped so that it read فعولا. فعولا is
   not a label anywhere (removed 6 Nov: فاعلا → فاعلن). The line is rewritten with transliterations. The name of the twin of فعولن
   (فعولات here) is left for Bu Nasser (METHODOLOGY §13).
5. **Her 44 corrections applied by script** (`pipeline/apply_owner_edits.py`, new; backups `prosodic_emirati_pronunciationbefore_owner-review-2026-11-09_*.xlsx`
   and `…before_owner-balance-2026-11-09_*.xlsx`; tables `data/backup/ds03_tables_before_fixes9_20261109_141844/`):
   - the **13 lines that started on a still letter** (R3), typed by her in the re-scan review workbook (sheet للمراجعة): tag `owner-review-2026-11-09`.
     All 13 R3 flags are gone; 6 lines are now sound (1 strict, 5 by licence), 5 are kasr candidates (ZAY-0136_15_S, MIT-0025_7_A, MIT-0079_2_A,
     ZAY-0034_9_S, TAN-0045_6_A), 2 still carry R2 (ZAY-0154_2_S, ZAY-0226_10_A).
   - the **31 balance lines** (sheet التصحيحات, column القراءة بعد): 24 were the engine's proposals accepted as they were, 7 she re-typed, 5 she
     reverted to the gold reading (not written). Tag `owner-balance-2026-11-09`. 23 of the 31 are sound (19 strict, 3 by licence, 1 by
     deviation); 8 are kasr candidates: MIT-0090_7_A (as before) and the 7 she re-typed, which fitted before only through a deviation and now
     fit no reference: MIT-0084_4_A, ZAY-0036_1_S, ZAY-0036_4_A, ZAY-0182_3_A, TAN-0060_8_A, TAN-0064_11_A, MIT-0090_10_A. **Findings for
     her, not changed again** (each is one sabab off its class or a different pattern; the review workbook of 9 Nov shows the difference).
   - Patterns learned from the 7 re-typed lines (outside the test split): P20 in-word vowel shift, P21 dropped hamza, P22 doubling with
     a fatḥa, P23 plain junction shift preferred to doubling; the اِ-prefix proposal rejected in 3 of 7 cases. METHODOLOGY §3; the first
     three are moves of `balance_poems.py` now.
6. **Result after apply → pull → scan → export (deviation layer on): 1,062 strict / 1,210 with licences / 1,233 with deviations of 1,326**;
   kasr candidates 72, flagged 21 (R1 16, R2 10, F1 1; R3 0); bands 25 / 20 / 11 / 2 (weak: ZAY-0149, TAN-0045). Deviation layer **off**:
   1,210 sound, 95 kasr, bands 21 / 21 / 13 / 3 (ZAY-0036 falls to weak at 50 %, MIT-0090 to 70.8 %). The layer now carries 23 lines
   (خبن 17, طي 9, كف 2, قبض 1). Readings untouched by any template: 529 (541 before; 12 of the 44 were untouched lines).
   Balance dry run with the layer off, after the fixes: 24 proposals (14 by the new in-word shift), 92 lines left (69 kasr, 19 flagged,
   4 blocked by another line) → `data/ds03/owner/DS03_balance_2026-11-09.xlsx`, not applied.

## 9 Nov 2026 (later) — Asma's decisions: the deviation layer, the nature of اِ, approval to update
1. **The deviation (zihāf) layer is applied, as the last priority** `[OWN]`: strict, then licence, then deviation; the three numbers are
   reported apart; balancing searches deviation-only lines for a strict or licence fit (`--no-zihaf` for the search). Bu Nasser's
   objection stays on record (6 Nov). METHODOLOGY §9, §11.2, §13; the skill and the datasheet. No code change in the verdict: it already
   tested the tiers in that order.
2. **The nature of her اِ work, learned** `[OWN: "my work with اِ prefix could be learnt"]`: in her 632 train/val readings 43 lines start
   with اِ, on 36 distinct stems, all words that begin with a consonant cluster in the dialect (اِنْت، اِمْنِل، اِلْيوم، اِلْحمد، اِعْطاك،
   اِبْلاك، اِيْعضّ، اِوْيا); she accepted the engine's اِ proposal on exactly such words and rejected it on سَلام، لَجِل، مِل, whose first
   letter carries its own vowel, shifting a vowel instead; an initial still و takes its own vowel (وِ 63, وُ 17 line-initial). So P24
   (METHODOLOGY §3): the balancing proposes اِ only for a stem she has written with اِ herself (`balance_poems.PROSTHETIC`, train/val only)
   and offers the و its vowel (kasra first). Code: `balance_poems.learn_prosthetic`, `prosthetic_ok`.
3. **Approval to update everything and move to the next phase** `[OWN]`: the 9 Nov balance proposals are applied by script (below), the
   tables, reports and docs refreshed, and the work committed.
4. **What was applied.** The first dry run after her fixes offered 20 proposals, but 6 of them re-proposed the very corrections she had
   overturned that morning, and the new in-word vowel shift was splitting doubled letters. So: `config/owner_holds.tsv` (12 lines whose
   proposal she overturned; her reading stands and balancing never proposes on them again), the shift restricted to the word end after a
   voweled letter, اِ restricted to her prosthetic stems (P24). The second dry run offered **5 proposals**, all from her own moves
   (ZAY-0018_1_A, ZAY-0149_5_S, ZAY-0154_2_S, ZAY-0198_9_A, ZAY-0198_11_A), applied with tag `owner-balance-2026-11-09b`
   (backup `prosodic_emirati_pronunciationbefore_owner-balance-2026-11-09b_*`). After pull → scan → export:
   **1,065 strict / 1,215 with licences / 1,238 with deviations of 1,326 (93.4 %)**; kasr candidates 69, flagged 19 (R1 15, R2 9, F1 1);
   bands 25 / 20 / 11 / 2; clean verse lines 581 of 663 (87.6 %); every line divided with separators (1,326 of 1,326); readings untouched by
   any template 525. Deviation tier off: 1,215 sound, bands 21 / 21 / 13 / 3. Report: `data/reports/rescan_2026-11-09/`; balance workbook
   `data/ds03/owner/DS03_balance_2026-11-09.xlsx` (sheet غير موافق بعد lists the 111 lines left, 12 of them her holds).
   Still open for Bu Nasser: the watad shift (146 lines), MIT-0063 Q-a to Q-c, the variant name of the three-foot الهجيني, the label of
   the extended form of فعولن (`//0/00`); the 7 unnamed poems (MIT-0055, MIT-0063, TAN-0045, ZAY-0034, ZAY-0136, ZAY-0149, ZAY-0198) are
   named at a later stage (item 2 of the next section).

## 9 Nov 2026 (evening) — Asma: the twin of فعولن, the workbook, housekeeping

1. **"The twin of فعولن is مفاعيلن"** `[OWN]`. "Twin" means the short/long pair of feet of §7 (فعولن ↔ مفاعيلن, فاعلن ↔ فاعلاتن; the
   longer is tried first, the shorter is the fallback; `prefer_longer` in `tafilat_v3.json`). The forms with one more still letter at the
   end (Bu Nasser's rule 4 of 6 Nov) are called **extended (مذال) forms** from now on, never twins; the wording is changed in METHODOLOGY
   §2 and §8, the skill, the datasheet and the comments of `bahr_library.py`. What stays open for Bu Nasser is only the *label* of the
   extended form of فعولن, `//0/00` (written فعولات; it occurs on 3 lines of ZAY-0018 and in library forms 4+, g10+, g11+).
2. **The unnamed poems** `[OWN]`: their meters "will be placed at a later stage". The 7 poems stay custom patterns with their divided
   class references; the re-scan summary and the workbook show «يُسمّى لاحقاً»; they are no longer listed as open for the next sitting.
3. **The owner's workbook shows the current method** `[OWN]`: "it still doesn't have separator and has the 2 and 3s which is an old
   methodology". `ds03_sync.py refresh` (replaces the retired `push`; `make ds03-refresh`, also part of `all`) rewrites only the script
   columns from the last scan and removes the 2s/3s columns (`khalil_seq`, `pattern_khalil`, `sounds_2_3`, `tafilat`, `scan`,
   `tafilat_options`, `fits_blueprint`, `departs_at`, `draft_scan`, `expert_check`, `fit_hint`, `recheck_why`, and on `poems` `pattern`,
   `meter_name`, `blueprint_*`, `meter_category`, `parent_bahr`, `coverage`). New script columns on train/val/test: `khalili`,
   `khalili_divided`, `syllabic` (ب – 0), `feet`, `verdict`, `fit` (strict / licence / deviation), `licences_used`, `deviation_used`,
   `flags`, `class_reference` — all divided with ` | `; on `poems`: `meter`, `meter_expert`, `reference_sadr`, `reference_ajuz`,
   `feet_sadr`, `feet_ajuz`, `sound_lines`, `lines`, `band`. The owner columns are compared before and after (set of row tuples) and the
   run aborts on any difference; backup `prosodic_emirati_pronunciationbefore_refresh_*`. Run on 9 Nov: 1,328 rows, owner columns
   identical, 1,326 lines with separators (the 2 excluded epigraph lines of MIT-0107 have no scan). The اقرأني sheet now says أسماء,
   not المالكة, and describes the script columns. `states` / `check` / `edits` (the letter-state script) are kept and refilled.
4. **Housekeeping** `[OWN: "delete what is not needed, keep what is needed"]`. Deleted from the repository (history in git, last at
   `d028958`): the finished once-scripts `metre_hints.py`, `learn_from_anchors3.py`, `learn_from_anchors4.py`, `apply_reading_rules.py`,
   `import_typed_lines.py`, `ds03_fill_expert.py`, `apply_mashtour.py`, `apply_duplicate_drops.py`, `drop_empty_bayts.py`,
   `add_book_poems_to_khaleeji.py`, `expert_marks_to_reading.py` (their rulings are logged here and their patterns live in
   `balance_poems.py`); `docs/glossary.md` (duplicate of METHODOLOGY §2); the 2s/3s comparison inside `rescan_ds03.py` (the "previous
   verdict" columns and the MIT-0016 old-vs-new section). Moved, not deleted (data is never committed): the superseded review workbooks
   of 4 Nov (`DS03_balance_2026-11-04`, `DS03_learned*`, `DS03_metre_hints`, `DS03_article_lam_proposal`, `DS03_readings_rules_proposal`,
   `train_second_eye`) to `data/backup/owner_workbooks_superseded_2026-11-09/`; the reports of 3 and 4 Nov to `data/reports/archive/`.
   Kept: the gold workbook, `DS03_reference_anchors.xlsx`, the balance workbooks of 6 and 9 Nov, the reports of 6 and 9 Nov, every
   backup, `load_expert_marks.py` / `apply_gold_allocation.py` / `ds03_charmodel.py` / `ds03_lexicon.py` / `prefill_reading.py` (tested,
   or imported by tested code). Numbers unchanged by any of this: 1,065 / 1,215 / 1,238 of 1,326; tests 195.

## 10 Nov 2026 — Asma: folds, seeds and uncertainty quantification (the evaluation protocol)
1. **Question and answer** `[OWN]`: "are we gonna use cross validation folds and different seeds to increase the number of data?".
   Answer recorded: folds and seeds add no data; they make the estimates trustworthy and let the final model train on all 632
   development lines. Data grows only through her readings; silver drafts are an ablation, never gold. She approved: "yes, go ahead
   and ensure documenting the methodology".
2. **Protocol** `[OWN]`, written in `docs/knowledge/EVALUATION_PROTOCOL.md` (ADR-0008; METHODOLOGY §0 index row and §14 pointer):
   5 poem-level folds over the 29 train + val poems, frozen once with the gold; test never in a fold; 3 seeds per configuration with
   mean, min–max and a bootstrap interval labelled "sampling noise only"; early stopping on the held-out fold; the final model trained
   on all development lines, scored on test once per seed in one table produced once; the learning curve redrawn with 3 seeds.
3. **Uncertainty quantification included** `[OWN: "i prefer uncertainty quantification be included"]`: a per-line score (higher =
   more likely wrong) from the reading model's token log-probabilities, sampling disagreement, CoCoA, CRF marginals, lexicon OOV,
   classical-vs-neural disagreement and the engine's flags; ranking by prediction–rejection ratio with oracle and random lines;
   isotonic calibration fitted out-of-fold with Brier score and reliability diagram; the abstention threshold set on calibrated
   confidence on the folds (the interface's "review" tier); in-domain against the poet-disjoint slice; one running example by id.
4. **Course items adopted** `[OWN: "learn learnables … see what else we can utilize"]` from her digest of the NLP course notebooks
   (items 1–100): hygiene asserts and trivial baselines on every table, span-level F1 for break spans, the collapse guard (half of
   broken and half of sound lines right), length buckets, seconds per hemistich, failure classes including verse leaks, the honest
   CI label, tokenization-tax and planted-claim tests for the hosted LLM baseline, invariance tests, "predict before you run"
   (`docs/experiments/MODEL_EXPERIMENT_LOG.md`). Excluded: agreement statistics (one expert), masked infilling, anything that
   generates verse. Parked to December: layer probes, attribution, influence functions, CKA, retrieval-glossing tests.
5. **Plan**: item 5 of `docs/plans/2026-11-09_next_steps.md` now carries the harness work (`folds.py`, `uq.py`, fold and seed
   arguments), the run matrix (about 27 ByT5 runs) and the ablations; it starts after the re-freeze (decision 1). Nothing was run
   today; the 5 Nov numbers stand as "on the 5 Nov gold, one seed".
6. **A different headline metric per task, and LM-Polygraph** `[OWN: "i want a different one per task and a suitable one … this is the quantification i wanna clone"]`:
   `EVALUATION_PROTOCOL.md` §4.1 gives each task its headline metric (WindowDiff for segmentation, B-cubed F1 for the normaliser, metrical edit
   distance for the reading step, Matthews correlation and span IoU for the verdict step, HTER for pronunciation correction, average
   precision with false alarms at recall 0.9 for rhyme, nDCG@10 and a noise robustness curve for search, average precision for semantic
   similarity, balance-band agreement per poem, a paired delta with a bootstrap interval for the LLM comparison, risk–coverage AUC and
   ECE for uncertainty). LM-Polygraph (MIT) was cloned to `third_party/lm-polygraph/` (git-ignored, reference code, not installed).
7. **Overnight run, 10–11 Nov** `[OWN: "go ahead and implement the plan and everything with metrics and folds … and the seeds with the folds"]`:
   implemented without supervision: `pipeline/eval/metrics.py` (all headline metrics, 12 tests), `folds.py` (folds written once to
   `data/ds03/tables/folds.csv`), rule-based scoring of rhyme breaches, segmentation (`src/emirati_poetry/segment.py`) and search
   (`results/rhyme_breach.md`, `segmentation.md`, `search_matchers.md`), the ByT5 fold runs (5 folds × 3 seeds, learning curve), `uq.py`.
   Not done, because they are hers or need something she has to give: the re-freeze tag and any single test run of a learned model, the
   hosted LLM rows (key and consent), the DS02 lexicon (Bu Nasser), installing LM-Polygraph into the environment. The test split was
   read once, for the segmentation rules (rule-based, 3 transcripts in test); no learned model saw it.
8. **Re-freeze, the reading metric, lexicon, segmentation, LLM** `[OWN 10 Nov 2026]`:
   - *Re-freeze* ("yes, re-freeze the last data we worked on"): tag `ds03-freeze-2026-11-09` on commit 4595e8a; hashes of the gold workbook, readings, scans, verdicts, poem labels, folds and the clean subset in `data/splits/freeze_2026-11-09.sha256`; entry in `docs/gold_change_log.md`. The single test run of the final model is made on this gold. The test run itself is still to be asked for.
   - *Reading metric* ("check the letters regardless of spaces; a vowel letter added before or at the end of a word is fine and expected, and dropping certain vowel letters; those patterns can be learnt from what I wrote in the reading column"): letters only, spaces and marks ignored, and adding or dropping a long-vowel letter at a word start or end is free when her readings do it at least 10 times (`pipeline/eval/letters.py`, table in `results/vowel_licences.md`: alif at start and end, yā' and alif maqsūra at the end). Mid-word vowel changes are never free. The metrical edit distance stays beside it because the vowel marks decide the meter. Letter-state task: per-letter accuracy and macro-F1 are the headline; line-exact is the harsh secondary view.
   - *Lexicon* ("I don't see a folder named ds02; if those are from books directly and linked to their poems then consider them approved; lexicon is not my focus for November"): entries taken from the diwans and linked to their poems count as approved. The lexicon is parked this month. The plan item that waited for Bu Nasser's confirmation of the term / meaning split is dropped for November.
   - *Segmentation* ("ensure that we have both methodology per task and segmentation from a paragraph, because the point is for it to recognise the shaṭrs"): `EVALUATION_PROTOCOL.md` §12 is the methodology per task; `src/emirati_poetry/segment_meter.py` cuts a paragraph into hemistichs by the meter, scored in `results/segmentation_paragraph.md`.
   - *LM-Polygraph and TensorBoard* ("please use it to quantify uncertainty", "yes please go ahead and install it"): both installed in `.venv`; LM-Polygraph without its pinned dependencies; its metric code cross-checks `uq.py` in `results/uq_polygraph_check.md`.
9. **Mark penalty, segmentation rules, model families** `[OWN 10 Nov 2026]`:
   - *Marks* ("do not penalise the type of mark if the real letter has a mark; more penalty if it is sukun but the model does not give it sukun"): `letters.mark_errors`: which vowel mark (fatha, damma, kasra, tanwin) costs nothing; a gold sukun the prediction does not give costs 1; a sukun the prediction adds on a moving letter 0.5; a vowel mark replaced by none or none by a vowel mark 0.5; long-vowel letters count like any letter (corrected 10 Nov: her readings mark them, 2005 sukun, 838 vowel mark, 39 none; a madd letter is nearly always sukun, a word-initial و or ي nearly always a vowel). Reported as mark error and sukun recall. The costs are set from her rule.
   - *Segmentation rules* (her two rule lists, pasted): used now: the meter window, the equal weight of sadr and ʿajuz, the length ceiling and the rhyme anchor on the second hemistich; layout rules (gap of 3 spaces, line breaks) were already in `segment.py`. Not used yet: the vocative / intro-phrase and dialect-word cues, which find where a poem starts inside prose. **No single baḥr is chosen** ("not the bahr yet"): every run is compared with every form; the earlier one-baḥr-per-poem pass was removed.
   - *Models* ("gemini, gpt, claude and OS + qwen + kimi; JODA and Tashkeela; the models from my lectures"): `docs/plans/2026-11-10_model_candidates.md`; the LLM script takes a provider.

10. **Penalty scheme from repeated words (10 Nov 2026, owner: "check the words repeated most, how they are written, only marks and written pronunciation").** Development pool, words seen 3 or more times: the mark pattern of a repeated word matches its majority pattern 95.3 % of the time. Variation is 0.6 % on the first letter, 4.0 % inside, 4.5 % on the last letter, mostly sukun against vowel on the last letter (it follows the next word). Scheme: a missed sukun inside a word costs 1; sukun against vowel on the last letter costs 0.5 (`END_SV`); the vowel type is free. Printed to reading respelling (396 lines with equal word counts): 16 % of letters edited; the biggest are a dropped alif at word start (182) or inside (103), a dropped lam inside a word (102), and added lam, nun, yā' and others. Only the edge vowel letters are free so far. TODO(owner): are a dropped inner lam (assimilation) and added doubling letters pronunciation spelling that should also be free?

11. **Updated error scheme from drops and adds (10 Nov 2026, owner: "form a pattern for when a letter is dropped and what it is; when a letter is added").** Counts are in `results/reading_patterns.md` (script `pipeline/eval/reading_patterns.py`). Findings: the word-start alif is dropped 82 % of the time, nearly always before a lam (the article); the article's lam is dropped about half the time, sun or moon letter does not predict it; an inner alif before a lam after a consonant (prefix + article) is dropped 59 %; the biggest additions are letters written twice (a shadda spelled out; 178 of 258 have a shadda in the print); a last-letter nun is added to tanwin words (37 of 38); an added last-letter lam (65) is the article lam of the next word moved onto the end of the previous word (the next word's alif drops), so it is no edit when spaces are ignored (corrected later the same day). Scheme in `letters._costs`: **0** for edge long-vowel letters learnt in item 8 and for a doubled letter; **0.5** for the article lam (second letter after an alif), an inner alif before a lam, a last-letter nun; **1** for everything else. Marks as in item 10. Result on all 632 lines (ByT5, 3 seeds): tolerant letter error 0.041 → 0.021, mark error 0.055, sukun recall 0.906, CER as scored unchanged 0.124. TODO(owner): whether the article lam should be fully free.

12. **Article lam, sun and moon letters, and the last-letter mark (10 Nov 2026, owner: "help me decide ... consider the harakat"; "decide the penalty scheme based on reality, not penalising a writing that has no issue").** Counts in `results/reading_patterns.md`. Moon letters: the article lam is never dropped mid-line; it is written on the previous word's end with its sukun (71) or kept with a sukun (34); whole at line start (8). Sun letters: either the doubled sun letter (first copy sukun, 14; same string as a lam) or the lam dropped with the previous word's last letter taking the sukun (32; one symbol fewer). The 50 added final lams are the moved article lam. The last-letter mark variation among repeated words (33) is mostly before ordinary words (30), so it is a metrical choice per line. Decision, with the principle "free if the Khalīlī string is the same, an error if a symbol is added, removed or moved": the article lam before a sun letter is free (lam or doubled letter are one sound); before a moon letter it costs 1; the article's alif after a prefix is free; the tanwin nun costs 1 (it is a symbol); the last-letter sukun costs the same as any sukun (`END_SV` removed). The letter metric cannot see a doubled letter reduced to one letter without a shadda; the metrical edit distance does. Supersedes the 0.5 classes of items 10 and 11.
