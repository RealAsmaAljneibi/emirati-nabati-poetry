KHALEEJI_SRC ?= $(HOME)/Documents/00 Master of Applied AI (MAAI)/raw/03_Deep Learning/00_course_project/poetry/data/processed
PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: extract dialogue groups gharadh test check-counts ds03-sheet ds03-states

extract:
	@mkdir -p data/backup && for f in data/manual/*.xlsx data/ds03/owner/*.xlsx; do [ -e "$$f" ] && cp -p "$$f" "data/backup/$$(basename "$$f" .xlsx)_$$(date +%Y%m%d).xlsx"; done; true
	$(PY) pipeline/extract_poems.py --src docs/diwans --out data/ds01/DS01_poems.xlsx --khaleeji "$(KHALEEJI_SRC)"

# Originality database: the owner's Gulf recited poems outside the UAE (PUB-001), DS01 structure. Needs `extract` first.
khaleeji:
	$(PY) pipeline/build_khaleeji.py --src "$(KHALEEJI_SRC)"

# Zayed exchange poems (المشاكاة / المردّة) linked into dialogues + the poets list. Needs `extract` and `gharadh` first.
dialogue:
	$(PY) pipeline/build_dialogue_links.py

# One group_id and one split per exchange / set of versions (ADR-0002). Needs `extract` and `dialogue` first.
groups:
	$(PY) pipeline/assign_groups.py

# DS04 gharadh taxonomy + labels, built from the books' own sections. Requires `extract`
# to have been run first (reads data/ds01/DS01_poems.xlsx). See
# docs/decisions/0001-ds04-gharadh-from-book-sections.md.
gharadh:
	$(PY) pipeline/build_ds04_gharadh.py

test:
	$(PY) -m pytest tests/

# DS01 poems per book vs docs/knowledge/Poem_Counts_by_Book.xlsx; accepted differences live in
# docs/knowledge/count_exceptions.csv (each needs a reason).
check-counts:
	$(PY) pipeline/check_counts.py

# DS03 reading gold (ADR-0003). ds03-sheet creates data/ds03/owner/prosodic_emirati_pronunciation.xlsx once (never overwrites);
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

# The interface on the real engine: `make serve` in one terminal (local engine on 127.0.0.1:8765), `make ui-live` in another.
.PHONY: serve ui-live
serve:
	$(PY) pipeline/serve_engine.py

ui-live:
	cd ui && VITE_ENGINE_URL=http://127.0.0.1:8765 npm run dev

# Retrain the reading model with the readings users confirmed in the interface (data/feedback/; test lines are dropped).
.PHONY: train-with-corrections
train-with-corrections:
	$(PY) pipeline/train_reading_model.py --force --with-corrections

# JSONL exports numbered as in Emirati_Poetry_Datasets_Spec3.xlsx: DS01 poems/hemistichs/id_map, DS12 segmentation.
# Mashtour re-split of an existing DS01 workbook (owner, 30 Oct 2026): apply-mashtour; `extract` does it on a full run.
.PHONY: ds01-export ds12-segmentation apply-mashtour
ds01-export:
	$(PY) pipeline/export_ds01.py

ds12-segmentation:
	$(PY) pipeline/build_ds12_segmentation.py

# DS03 sync between the owner's workbook and data/ds03/ (ADR-0005). Close Excel before ds03-refresh / ds03-all.
# ds03-refresh rewrites only the script columns of the owner's workbook from the last scan (owner fields are checked unchanged).
.PHONY: ds03-pull ds03-scan ds03-refresh ds03-export ds03-all scan rescan-ds03
ds03-pull:
	$(PY) pipeline/ds03_sync.py pull

ds03-scan:
	$(PY) pipeline/ds03_sync.py scan

ds03-refresh:
	$(PY) pipeline/ds03_sync.py refresh

ds03-export:
	$(PY) pipeline/ds03_sync.py export

ds03-all:
	$(PY) pipeline/ds03_sync.py all

# DS03-v3 scan (ADR-0007). `make scan POEM=<poem_id>` prints one poem's scan; `make rescan-ds03` writes data/reports/rescan_<date>/.
scan:
	@test -n "$(POEM)" || { echo "usage: make scan POEM=<poem_id>"; exit 2; }
	$(PY) pipeline/scan_poem.py $(POEM)

rescan-ds03:
	$(PY) pipeline/rescan_ds03.py

balance:  ## poem-level balancing dry run (add APPLY=1 to write)
	.venv/bin/python pipeline/balance_poems.py $(if $(APPLY),--apply,)

# Reproduce every table in results/ (val; test is run once by hand: python pipeline/eval/final_test.py {crf|lexicon|byt5} then `report`).
# Needs data/ (git-ignored), the packages of requirements.txt and, for the ByT5 rows, data/models/fine_tashkeel (Hugging Face basharalrfooh/Fine-Tashkeel).
.PHONY: eval eval-quick
eval-quick:
	$(PY) pipeline/eval/gold_audit.py
	$(PY) pipeline/eval/gold_validity.py
	$(PY) pipeline/eval/crf_baseline.py
	$(PY) pipeline/eval/inject_errors.py
	$(PY) pipeline/eval/reading_models.py lexicon
	$(PY) pipeline/eval/make_report.py

eval: eval-quick
	for r in 8 16; do for e in 12 25; do $(PY) pipeline/eval/reading_models.py byt5 --r $$r --n 316 --epochs $$e --tag byt5_r$${r}_n316$$( [ $$e = 25 ] && echo _e25 ); done; done
	for n in 100 200 300; do $(PY) pipeline/eval/reading_models.py byt5 --r 16 --n $$n --epochs 25 --tag byt5_r16_n$${n}_e25; done
	$(PY) pipeline/eval/make_report.py
	$(PY) pipeline/eval/final_test.py report
