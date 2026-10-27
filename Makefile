PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: extract gharadh test check-counts

extract:
	@mkdir -p data/manual/backup && for f in data/manual/*.xlsx; do [ -e "$$f" ] && cp -p "$$f" "data/manual/backup/$$(basename "$$f" .xlsx)_$$(date +%Y%m%d).xlsx"; done; true
	$(PY) extract_poems.py --src docs/diwans --out data/processed/DS01_poems.xlsx

# DSK: the owner's Khaleeji recited poems (Nabat-AI DL project) in DS01 shape. Needs `extract` first.
KHALEEJI_SRC ?= $(HOME)/Documents/00 Master of Applied AI (MAAI)/raw/03_Deep Learning/00_course_project/poetry/data/processed
khaleeji:
	$(PY) build_khaleeji.py --src "$(KHALEEJI_SRC)"

# DS04 gharadh taxonomy + labels, built from the books' own sections. Requires `extract`
# to have been run first (reads data/processed/DS01_poems.xlsx). See
# docs/decisions/0001-ds04-gharadh-from-book-sections.md.
gharadh:
	$(PY) build_ds04_gharadh.py

test:
	$(PY) -m pytest tests/

# DS01 poems per book vs docs/knowledge/Poem_Counts_by_Book.xlsx; accepted differences live in
# docs/knowledge/count_exceptions.csv (each needs a reason).
check-counts:
	$(PY) check_counts.py
