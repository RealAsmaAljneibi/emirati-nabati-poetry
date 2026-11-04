# Gold audit, 5 Nov 2026

Read-only audit of the 1,328 confirmed readings in `prosodic_emirati_pronunciation.xlsx`. No reading, no `original_text` and no gold file was changed.

## The rule

A line belongs to the **clean subset** when its `marks_source` tag, which records only the **last** change to the line, is one of: `hand`, `owner-corrected`, `llm-fewshot:*`, `owner-rules-*`, `reviewer-accepted-*`. In all of these no baḥr template was in view when the reading was last changed. Everything else was adjusted or edited with a template visible (engine-proposed corrections, and the owner's own edits on the anchors sheet).

Subset size: **541 of 1328** lines. Frozen in `data/splits/clean_eval_subset.txt` (one hemistich_id per line, sorted); sha256 of that file: `0ab37d588cd062399d276fad6bac0738b5a45fc363d6957cf658a36b2b34e083`.

## Counts by split

| split | gold lines | clean | excluded |
|---|---|---|---|
| train | 316 | 122 | 194 |
| val | 316 | 135 | 181 |
| test | 696 | 284 | 412 |

## The "91 excluded lines" in the task brief does not match the data

The brief expects 91 excluded lines. The data gives **787 excluded** of 1328. 91 equals 632 (train + val) minus 541, but the 541 is counted over all 1,328 lines, and train+val holds 257 clean lines (so 375 excluded there). Nothing was forced to match. The full per-line list (id, split, tag, last change) is in `data/reports/gold_audit_lines.csv` (git-ignored).

## Tags kept

| tag | lines |
|---|---|
| `hand` | 96 |
| `llm-fewshot:claude-sonnet-5-5` | 6 |
| `llm-fewshot:lexicon-charmodel` | 6 |
| `llm-fewshot:lexicon-charmodel+poem-adapt` | 2 |
| `owner-corrected` | 373 |
| `owner-rules-2026-11-04` | 38 |
| `reviewer-accepted-2026-11-04` | 18 |
| `reviewer-accepted-2026-11-04+rules` | 2 |

## Tags excluded, with the reason and the time of the last change

The tag stores no timestamp of its own. The time is that of the round that wrote it, taken from the backup the round made just before it wrote (`data/backup/prosodic_before_*`). The final scanner run is 2026-11-04 20:11:16 (data/reports/rescan_2026-11-04); every excluded tag was written before it, so a scanner result existed before each of these changes.

| tag | lines | last change (round) | reason excluded |
|---|---|---|---|
| `metre-guided-2026-11-04` | 42 | 2026-11-04 13:40:57 (backup before metre) | engine-proposed, template as hint |
| `owner-anchor-2026-11-04` | 14 | 2026-11-04, anchors sheet round a (backups prosodic_before_*) | owner edit with the template visible on the anchors sheet |
| `owner-anchor-2026-11-04b` | 19 | 2026-11-04, anchors sheet round b (backups prosodic_before_*) | owner edit with the template visible on the anchors sheet |
| `owner-anchor-2026-11-04c` | 6 | 2026-11-04, anchors sheet round c (backups prosodic_before_*) | owner edit with the template visible on the anchors sheet |
| `owner-anchor-2026-11-04d` | 36 | 2026-11-04, anchors sheet round d (backups prosodic_before_*) | owner edit with the template visible on the anchors sheet |
| `owner-anchor-2026-11-04e` | 1 | 2026-11-04, anchors sheet round e (backups prosodic_before_*) | owner edit with the template visible on the anchors sheet |
| `owner-article-lam-2026-11-04` | 2 | 2026-11-04 15:07:20 (backup before lam) | engine-proposed, template as hint |
| `owner-balance-2026-11-04` | 215 | 2026-11-04 18:15:55 (backup before balance) | engine-proposed, template as hint |
| `owner-learned-rule-2026-11-04` | 359 | 2026-11-04 13:15:51 (backup before learned) | engine-proposed, template as hint |
| `owner-learned2-2026-11-04` | 11 | 2026-11-04 15:08:52 (backup before learned2) | engine-proposed, template as hint |
| `owner-learned3-2026-11-04` | 45 | 2026-11-04 15:24:32 (backup before learn3) | engine-proposed, template as hint |
| `owner-learned4-2026-11-04` | 37 | 2026-11-04 17:50:15 (backup before learn4) | engine-proposed, template as hint |

## Per-poem counts

| poem | split | lines | clean | excluded |
|---|---|---|---|---|
| MIT-0025 | test | 20 | 1 | 19 |
| MIT-0027 | test | 20 | 7 | 13 |
| MIT-0040 | test | 40 | 19 | 21 |
| MIT-0042 | test | 34 | 14 | 20 |
| MIT-0079 | test | 32 | 8 | 24 |
| MIT-0090 | test | 24 | 9 | 15 |
| MIT-0098 | test | 20 | 8 | 12 |
| MIT-0106 | test | 24 | 4 | 20 |
| MIT-0107 | test | 26 | 15 | 11 |
| MIT-0115 | test | 30 | 10 | 20 |
| MIT-0119 | test | 12 | 5 | 7 |
| TAN-0007 | test | 20 | 6 | 14 |
| TAN-0045 | test | 20 | 10 | 10 |
| ZAY-0002 | test | 16 | 7 | 9 |
| ZAY-0004 | test | 20 | 1 | 19 |
| ZAY-0006 | test | 18 | 9 | 9 |
| ZAY-0012 | test | 36 | 17 | 19 |
| ZAY-0034 | test | 20 | 14 | 6 |
| ZAY-0039 | test | 18 | 5 | 13 |
| ZAY-0048 | test | 16 | 7 | 9 |
| ZAY-0094 | test | 10 | 1 | 9 |
| ZAY-0149 | test | 24 | 20 | 4 |
| ZAY-0154 | test | 36 | 13 | 23 |
| ZAY-0184 | test | 20 | 13 | 7 |
| ZAY-0198 | test | 32 | 26 | 6 |
| ZAY-0202 | test | 24 | 6 | 18 |
| ZAY-0214 | test | 18 | 6 | 12 |
| ZAY-0226 | test | 26 | 7 | 19 |
| ZAY-0227 | test | 40 | 16 | 24 |
| MIT-0017 | train | 24 | 6 | 18 |
| MIT-0035 | train | 20 | 9 | 11 |
| TAN-0012 | train | 26 | 6 | 20 |
| TAN-0046 | train | 22 | 7 | 15 |
| TAN-0064 | train | 24 | 4 | 20 |
| TAN-0065 | train | 24 | 0 | 24 |
| ZAY-0001 | train | 20 | 10 | 10 |
| ZAY-0016 | train | 14 | 3 | 11 |
| ZAY-0037 | train | 16 | 8 | 8 |
| ZAY-0040 | train | 24 | 16 | 8 |
| ZAY-0042 | train | 16 | 8 | 8 |
| ZAY-0044 | train | 22 | 6 | 16 |
| ZAY-0045 | train | 22 | 6 | 16 |
| ZAY-0058 | train | 22 | 16 | 6 |
| ZAY-0059 | train | 20 | 17 | 3 |
| MIT-0016 | val | 28 | 9 | 19 |
| MIT-0043 | val | 28 | 8 | 20 |
| MIT-0055 | val | 28 | 9 | 19 |
| MIT-0063 | val | 14 | 11 | 3 |
| MIT-0084 | val | 28 | 11 | 17 |
| TAN-0060 | val | 20 | 6 | 14 |
| ZAY-0018 | val | 10 | 5 | 5 |
| ZAY-0024 | val | 20 | 17 | 3 |
| ZAY-0036 | val | 16 | 2 | 14 |
| ZAY-0038 | val | 22 | 4 | 18 |
| ZAY-0136 | val | 34 | 31 | 3 |
| ZAY-0182 | val | 26 | 11 | 15 |
| ZAY-0196 | val | 22 | 5 | 17 |
| ZAY-0219 | val | 20 | 6 | 14 |

## Caveats

- A clean tag does not prove the owner never saw a scan: review workbooks with fit columns existed from 3 Nov, so `owner-corrected` lines may still be scanner-influenced. The subset is *template-untouched*, not scanner-blind.
- Test gold was produced by correcting model drafts (datasheet, 31 Oct note); the subset does not remove that anchoring.
- The tag records the last change only; a line first adjusted and later hand-corrected would show as clean.
- Poems with no clean line: TAN-0065.
