.PHONY: extract gharad test check-counts

extract:
	python3 extract_poems.py --src docs/diwans --out data/processed/DS01_poems.xlsx

# DS04 gharad taxonomy + labels, built from the books' own sections. Requires `extract`
# to have been run first (reads data/processed/DS01_poems.xlsx). See
# docs/decisions/0001-ds04-gharad-from-book-sections.md.
gharad:
	python3 build_ds04_gharad.py

test:
	pytest tests/

# TODO(Step 2): write a script that compares data/processed/DS01_poems.xlsx poem counts
# per book against docs/knowledge/Poem_Counts_by_Book.xlsx and fails on mismatch.
check-counts:
	@echo "TODO(Step 2): counts check not implemented yet"
