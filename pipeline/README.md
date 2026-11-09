# pipeline/ — what each script is for

Run recurring steps with `make` (see the Makefile). Scripts marked **once** were run on their date and are kept as the audit
trail of that change; they write backups to `data/backup/` first and are not part of any regular run.

## DS01 — corpus
| script | role |
|---|---|
| `extract_poems.py`, `fix_text.py`, `footnotes.py`, `manual_review.py`, `measure_joined.py` | books → DS01 (`make extract`) |
| `text_fixes.py` | the only way `original_text` changes (with `config/text_corrections.tsv`) |
| `zayed_pages.py`, `build_dialogue_links.py`, `assign_groups.py`, `mine_exchange_cues.py` | pages, exchange links, groups and splits |
| `mashtour.py`, `check_counts.py`, `build_transcription_queue.py`, `export_ds01.py` | mashtour set, count check, transcription queue, JSONL export |
| `khaleeji.py`, `build_khaleeji.py` | Khaleeji originality database |
| `poet_disjoint_slice.py` | poet-disjoint test slice |
| once: `apply_gold_allocation.py` | the gold allocation (1 Nov); the other one-time corpus rulings of 30 Oct – 1 Nov were applied and their scripts removed on 9 Nov 2026 (see below) |

## DS03 — reading gold and scan
| script | role |
|---|---|
| `ds03_sync.py` | owner workbook ⇄ JSONL tables (`make ds03-pull / ds03-scan / ds03-refresh / ds03-export`); `refresh` rewrites only the workbook's script columns from the last scan, with separators, and aborts if an owner column would change |
| `ds03_scan_v3.py`, `rescan_ds03.py`, `scan_poem.py` | the DS03-v3 scan, the full re-scan report (`make rescan-ds03`), one poem on screen |
| `balance_poems.py` | poem-level balancing from the owner's own move set; dry run by default (`make balance`, `APPLY=1` writes); `config/owner_holds.tsv` lists lines it never touches |
| `apply_owner_edits.py` | carries the owner's edited cells from a review workbook into the gold workbook (backup, lock check, `marks_source` tag) |
| `check_reading_conventions.py`, `ds03_states.py` | reading checks and letter states (`states` / `check` / `edits` columns) |
| `ds03_lexicon.py`, `ds03_charmodel.py`, `prefill_reading.py`, `build_ds03_readings.py` | drafting aids for readings (never gold) |
| once: `load_expert_marks.py`, `apply_gold_allocation.py` | Bu Nasser's marks and the gold allocation (imported by `prefill_reading.py`) |

Removed on 9 Nov 2026 (finished one-time steps; last in git at `d028958`, rulings in `docs/expert-rulings.md`): `metre_hints.py`,
`learn_from_anchors3.py`, `learn_from_anchors4.py`, `apply_reading_rules.py`, `import_typed_lines.py`, `ds03_fill_expert.py`,
`expert_marks_to_reading.py`, `apply_mashtour.py`, `apply_duplicate_drops.py`, `drop_empty_bayts.py`, `add_book_poems_to_khaleeji.py`.

## Other datasets and interface
`build_ds04_gharadh.py` (DS04), `build_ds12_segmentation.py` (DS12), `build_feature_registry.py` (interface cards),
`build_formulaic_candidates.py` (not run yet; capstone).
