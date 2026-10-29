KHALEEJI_SRC ?= $(HOME)/Documents/00 Master of Applied AI (MAAI)/raw/03_Deep Learning/00_course_project/poetry/data/processed
PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: extract dialogue gharadh test check-counts ds03-sheet ds03-states

extract:
	@mkdir -p data/manual/backup && for f in data/manual/*.xlsx; do [ -e "$$f" ] && cp -p "$$f" "data/manual/backup/$$(basename "$$f" .xlsx)_$$(date +%Y%m%d).xlsx"; done; true
	$(PY) pipeline/extract_poems.py --src docs/diwans --out data/processed/DS01_poems.xlsx --khaleeji "$(KHALEEJI_SRC)"

# Originality database: the owner's Gulf recited poems outside the UAE (PUB-001), DS01 structure. Needs `extract` first.
khaleeji:
	$(PY) pipeline/build_khaleeji.py --src "$(KHALEEJI_SRC)"

# Zayed exchange poems (المشاكاة / المردّة) linked into dialogues + the poets list. Needs `extract` and `gharadh` first.
dialogue:
	$(PY) pipeline/build_dialogue_links.py

# DS04 gharadh taxonomy + labels, built from the books' own sections. Requires `extract`
# to have been run first (reads data/processed/DS01_poems.xlsx). See
# docs/decisions/0001-ds04-gharadh-from-book-sections.md.
gharadh:
	$(PY) pipeline/build_ds04_gharadh.py

test:
	$(PY) -m pytest tests/

# DS01 poems per book vs docs/knowledge/Poem_Counts_by_Book.xlsx; accepted differences live in
# docs/knowledge/count_exceptions.csv (each needs a reason).
check-counts:
	$(PY) pipeline/check_counts.py

# DS03 reading gold (ADR-0003). ds03-sheet creates data/manual/DS03_readings.xlsx once (never overwrites);
# ds03-states fills states/check/edits from the owner's typed readings (close Excel first).
ds03-sheet:
	$(PY) pipeline/build_ds03_readings.py

ds03-states:
	$(PY) pipeline/ds03_states.py

# Interface (ui/): ui-dev starts the dev server; ui-test runs vitest, lint and the type-check.
.PHONY: ui-dev ui-test
ui-dev:
	cd ui && npm install --no-audit --no-fund && npm run dev

ui-test:
	cd ui && npm run test && npm run lint && npm run typecheck
