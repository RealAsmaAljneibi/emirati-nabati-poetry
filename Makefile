.PHONY: extract test check-counts

# TODO(Step 2): extract_poems.py currently reads a flat source folder (e.g. --src diwans)
# with hardcoded filenames. Now that books live under data/raw/BK-xxx/, the script needs
# updating before this target will actually run. Keep its extraction behaviour unchanged.
extract:
	python3 extract_poems.py --src data/raw --out data/processed/DS01_poems.xlsx

test:
	pytest tests/

# TODO(Step 2): write a script that compares data/processed/DS01_poems.xlsx poem counts
# per book against docs/knowledge/Poem_Counts_by_Book.xlsx and fails on mismatch.
check-counts:
	@echo "TODO(Step 2): counts check not implemented yet"
