# AI tool use log

Feeds the capstone "AI Tool Use Disclosure" appendix (MAAI_Final_Project_Rules_2026.docx §8).
One line per session that produced accepted code, text or analysis: date, tool/model,
purpose, what was accepted, how it was verified.

| Date | Tool / model | Purpose | Accepted output | Verification |
|---|---|---|---|---|
| 2026-09-29 | Claude Code (claude-sonnet-5) | Repo restructure: read the capstone tracker + binding docs, proposed and applied the directory skeleton (docs/, data/, src/, tests/, skills scaffolding) | File moves, empty skeleton files, README.md, RIGHTS.md, .gitignore, requirements.txt, Makefile | Directory tree and file counts reviewed by owner in-session; no code logic or data content was generated or altered |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Moved book source files from data/raw/ into docs/diwans/; updated extract_poems.py's SOURCES paths to match and fixed a pre-existing BK-002→BK-001 citation mislabeling found during the earlier restructure; installed pytesseract | extract_poems.py edits (paths + ref fix), README_extract_poems.md, Makefile, RIGHTS.md, README.md updates | Ran the pipeline against all 4 sources (zayed, mitrif full; tannaf, majidi on small --pages ranges) and confirmed correct output, including the corrected BK-001 citation, before writing this log entry |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Full DS01 extraction run (511 poems); built DS04 gharadh taxonomy + labels from the books' own section headers (no taxonomy invented — see ADR-0001) | build_ds04_gharadh.py, docs/decisions/0001-ds04-gharadh-from-book-sections.md, data/processed/DS04_*.csv (git-ignored), Makefile `gharadh` target | Verified match counts per book (BK-001 224/227 exact, BK-007 126/127 fuzzy, BK-006 48/114 fuzzy — flagged low, BK-005 20/20 by position — flagged unverified) before writing the ADR; gharadh_label_en and the exchange_type/gharadh merge question left TODO(expert), not guessed |
