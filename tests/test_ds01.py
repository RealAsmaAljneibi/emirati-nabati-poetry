"""Checks on the DS01 extraction output (data/processed/DS01_poems.xlsx, produced by `make extract`).

DS01 is git-ignored; these tests skip when it has not been generated.
"""
import re
from pathlib import Path

import openpyxl
import pytest

import check_counts
import extract_poems

ROOT = Path(__file__).resolve().parents[1]
DS01 = ROOT / "data/processed/DS01_poems.xlsx"
SPEC = ROOT / "docs/inputs/Emirati_Poetry_Datasets_Spec2.xlsx"
RIGHTS = ROOT / "RIGHTS.md"

needs_ds01 = pytest.mark.skipif(not DS01.exists(), reason="run `make extract` first")


@pytest.fixture(scope="module")
def ds01():
    wb = openpyxl.load_workbook(DS01, read_only=True)
    out = {}
    for name in ("poems", "hemistichs", "review"):
        rows = list(wb[name].values)
        out[name] = [dict(zip(rows[0], r)) for r in rows[1:]]
        out[name + "_cols"] = list(rows[0])
    return out


def spec_columns(table):
    ws = openpyxl.load_workbook(SPEC)["DS01 Poem corpus"]
    cols = []
    for t, col, _type, req, *_ in ws.iter_rows(min_row=16, values_only=True):
        if t == table and col:
            cols.append((col, req))
    return cols


@needs_ds01
def test_poems_columns_match_spec(ds01):
    spec = [c for c, _ in spec_columns("poems.jsonl")]
    assert ds01["poems_cols"] == spec + ["phase1_use"]  # phase1_use: project flag, not in the spec


@needs_ds01
def test_hemistich_columns_match_spec(ds01):
    spec = spec_columns("hemistichs.jsonl")
    required = {c for c, req in spec if req != "Auto"}
    allowed = {c for c, _ in spec}
    got = set(ds01["hemistichs_cols"])
    assert required <= got <= allowed  # normalised_text is Auto, filled by the later normaliser


def cleared_sources():
    text = RIGHTS.read_text(encoding="utf-8")
    section = text.split("## Status: all 8 books cleared", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| (BK-\d{3}) \|", section, re.M))


def test_rights_lists_all_eight_books_as_cleared():
    assert cleared_sources() == {f"BK-00{i}" for i in range(1, 9)}


@needs_ds01
def test_every_row_has_a_cleared_source_id(ds01):
    cleared = cleared_sources()
    for row in ds01["poems"]:
        m = re.match(r"(BK-\d{3})", row["source_ref"] or "")
        assert m, f"{row['poem_id']}: no source id in source_ref {row['source_ref']!r}"
        assert m.group(1) in cleared, f"{row['poem_id']}: {m.group(1)} not cleared in RIGHTS.md"
        assert row["permission"] == "cleared"


@needs_ds01
def test_no_empty_hemistichs_in_complete_poems(ds01):
    flagged = {r["poem_id"] for r in ds01["review"]}
    bad = [h["hemistich_id"] for h in ds01["hemistichs"]
           if h["poem_id"] not in flagged and not (h["original_text"] or "").strip()]
    assert not bad, f"empty hemistichs in poems not flagged for review: {bad[:10]}"


@needs_ds01
def test_poem_ids_unique_and_n_abyat_consistent(ds01):
    ids = [p["poem_id"] for p in ds01["poems"]]
    assert len(ids) == len(set(ids))
    per_poem = {}
    for h in ds01["hemistichs"]:
        per_poem[h["poem_id"]] = max(per_poem.get(h["poem_id"], 0), h["bayt_no"])
    for p in ds01["poems"]:
        assert per_poem.get(p["poem_id"], 0) == p["n_abyat"]


@needs_ds01
def test_counts_match_poem_counts_by_book():
    failures = [r for r in check_counts.check() if r[3] == "FAIL"]
    assert not failures, f"run `make check-counts`: {failures}"


# --- extract_poems.py helpers (no source books needed) ---
def test_norm_key_ignores_diacritics_and_alef_variants():
    assert extract_poems.norm_key("أَحمَد") == extract_poems.norm_key("احمد")


def test_clean_line_collapses_whitespace_and_fixes_ligature():
    assert extract_poems.clean_line("  اهلل ‏  أكبر ") == "الله أكبر"


def test_split_is_deterministic_and_valid():
    assert extract_poems.assign_split("ZAY-0001") == extract_poems.assign_split("ZAY-0001")
    assert {extract_poems.assign_split(f"k{i}") for i in range(200)} == {"train", "val", "test"}


def test_all_sources_are_cleared():
    assert {c["permission"] for c in extract_poems.SOURCES.values()} == {"cleared"}


@needs_ds01
def test_original_text_is_kept_and_tatweel_only_stripped_in_normalised(ds01):
    for h in ds01["hemistichs"]:
        assert "\u0640" not in (h["normalised_text"] or "")
        assert (h["normalised_text"] or "") == (h["original_text"] or "").replace("\u0640", "")


@needs_ds01
@pytest.mark.parametrize("prefix", ["ZAY", "MIT"])
def test_joined_word_rate_is_low(prefix):
    """Hemistichs with a token of more than 12 letters (tatweel excluded) = words run together."""
    import measure_joined
    n, bad, examples = measure_joined.measure(DS01)[prefix]
    assert bad / n <= 0.01, f"{prefix}: {bad}/{n} hemistichs have joined words, e.g. {examples[:3]}"
