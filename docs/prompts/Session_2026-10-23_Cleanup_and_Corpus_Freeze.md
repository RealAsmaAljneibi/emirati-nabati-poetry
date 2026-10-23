# Session prompt — Clean-up and corpus freeze (23 Oct 2026)
Paste the block below into Claude Code at the repo root. Run it BEFORE the master prompt, in a separate session.

```
Context: Emirati Poetry repo. Last commit 480e7af (29 Sep 2026).
Phase 1 is my MAAI7601 NLP course project, due late Nov 2026.
My professor approved ONLY these six items for Phase 1:
  1. rhythm consistency + rhyme checking
  2. verse segmentation (bayt → ṣadr / ʿajuz)
  3. spelling normalisation
  4. pronunciation correction
  5. similar poem/verse search, lexical + frozen pretrained embeddings
  6. a simple interface
Everything else is capstone. That includes DS04 gharadh.

Binding rules for this session:
- Never use meter vocabulary (meter, wazn, bahr, وزن, بحر, بحور,
  tafʿīla). Nabati is judged only on within-poem rhythm (الإيقاع) and
  rhyme (القافية).
- Never write or invent any verse. Use «[بيت: corpus_id]» as a
  placeholder.
- No inter-annotator agreement or kappa.
- One expert: Aidha bin Masoud (Bu Nasser).
- ALL 8 books (Tier 1 and Tier 2) are cleared for retrieval, training
  and fine-tuning, non-commercial; the holders confirmed this in
  Oct 2026. Do not block or warn about using any of them.

Do these in order. Commit after each task with a clear message.

TASK 0 — Environment and workbooks
- Create a project virtual environment (.venv) and install openpyxl
  and anything else the existing scripts need. Add or update
  requirements.txt.
- docs/inputs/Emirati_Poetry_Datasets_Spec2.xlsx (modified) and
  docs/inputs/Nabati_All_Needs.xlsx (new) are my 3 Oct 2026 versions,
  rescoped to the professor's feedback:
    green = Nov
    amber = my call
    rest  = capstone
- Diff Spec2 against the committed version and summarise the changes
  in ≤10 bullets.
- From Nabati_All_Needs, list the green and amber needs.
- Then commit both files, plus docs/prompts/.

TASK 1 — Rename gharad → gharadh everywhere
- Rename everything that uses the old spelling:
    file and folder names (use git mv)
    script names (build_ds04_gharad.py → build_ds04_gharadh.py)
    the Makefile target (make gharadh)
    function, variable and column names
    ADR-0001 (file name and text)
    docs, READMEs, the AI-use log, tests and data/processed outputs
- Do NOT change the Arabic غرض.
- Regenerate the DS04 outputs with the renamed script; do not
  hand-edit them. Confirm the contents are identical apart from the
  names.
- Verify with a case-insensitive search for "gharad" not followed by
  "h". The result must be zero hits.
- Add tests/guardrails/test_naming.py so this stays at zero.

TASK 2 — Rights
- Update RIGHTS.md and the Rights Tracker sheet in
  docs/inputs/Emirati_Poetry_Capstone_Tracker_Filled_checked.xlsx:
  all 8 books (Tier 1 and Tier 2) are cleared for retrieval, training
  and fine-tuning (non-commercial), confirmed by the holders in
  Oct 2026. The owner holds the emails. If a "date confirmed" field
  exists, ask me for the dates; if I don't answer, write "Oct 2026".
  Drop the Tier 1/Tier 2 split in favour of a single "cleared" status,
  and keep the old tier in a note column for history.
- Remove any code, TODO or doc text that blocks, quarantines or warns
  about these books.
- List the newly cleared books that are not yet extracted, with their
  format (docx, text PDF or scan). Do NOT extract them in this
  session.

TASK 3 — Park DS04
- Add a short "Status: parked until Dec 2026 (capstone)" note to
  ADR-0001 and the DS04 README.
- Do no further DS04 matching work.

TASK 4 — Freeze the corpus (GATE: show me your evidence before you
change any data)
a) Zayed vol. 2: find the 2 missing poems (headings without the
   heading style). Fix extraction so it catches them, not by hand.
b) Al-Majidi: DS01 has 36 rows, but Poem_Counts_by_Book.xlsx lists
   about 20 poems. Show me 5 example rows so I can see whether poems
   were split wrongly, whether quoted verse got picked up from the
   prose, or whether the counts file is wrong. Propose a fix, then
   wait for my OK.
c) Implement `make check-counts`: compare DS01 poems per book with
   Poem_Counts_by_Book.xlsx and fail on any mismatch, unless an
   accepted difference is listed in a small exceptions file that
   gives a reason.
d) Report OCR quality per book (e.g. % of hemistichs with suspicious
   characters or empty ṣadr/ʿajuz), so I can choose which books feed
   the gold rhythm sample. My plan: mainly Zayed and Bin Mitrif, with
   Tannaf as a robustness slice.
e) When check-counts passes, ASK me before tagging corpus-v1.

TASK 5 — Tests
Add pytest tests for extract_poems.py and the DS01 output:
- schema columns match Datasets_Spec2 DS01
- every row has a source_id that is listed as cleared in RIGHTS.md
- no empty hemistichs in poems flagged complete
- counts match (reuse check-counts)

TASK 6 — Wrap up
- Append this session to docs/ai-use-log.md: date, tool/model,
  purpose, what was accepted, and how it was verified.
- Final report (≤15 lines): what changed, test results, the
  decisions you need from me, and the next 3 steps toward the
  segmentation and rhythm/rhyme features in src/.

Do not start building the Phase 1 features or writing agent skills in
this session.
```
