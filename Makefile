.PHONY: extract test check-counts

extract:
	python3 extract_poems.py --src docs/diwans --out data/processed/DS01_poems.xlsx

test:
	pytest tests/

# TODO(Step 2): write a script that compares data/processed/DS01_poems.xlsx poem counts
# per book against docs/knowledge/Poem_Counts_by_Book.xlsx and fails on mismatch.
check-counts:
	@echo "TODO(Step 2): counts check not implemented yet"
