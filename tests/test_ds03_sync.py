"""pipeline/ds03_sync.py on a synthetic corpus (letters of no language, no verse): pull, scan (DS03-v3), export."""
import json
import os

import pytest
from openpyxl import Workbook, load_workbook

import ds03_sync as sync

HEAD = ["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "reading", "disputed", "owner_note",
        "expert_note", "states", "check", "edits", "reading_suggested", "marks_source", "reading_status"]


def jl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def moving(*sounds):
    return " ".join("بَ" * (n - 1) + "بْ" for n in sounds)


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ds01, out = tmp_path / "ds01", tmp_path / "ds03"
    ds01.mkdir()
    hems = []
    for n in (1, 2, 3):
        hems += [{"hemistich_id": f"P1_{n}_S", "poem_id": "P1", "bayt_no": n, "position": "sadr", "original_text": "ببب ببب"},
                 {"hemistich_id": f"P1_{n}_A", "poem_id": "P1", "bayt_no": n, "position": "ajuz", "original_text": "ببب ببب"}]
    hems += [{"hemistich_id": f"P2_{n}_M", "poem_id": "P2", "bayt_no": n, "position": "mashtour", "original_text": "ببب"} for n in (1, 2)]
    jl(ds01 / "hemistichs.jsonl", hems)
    jl(ds01 / "poems.jsonl", [{"poem_id": "P1", "poet": "x", "book_id": "BK", "source_ref": "r", "split": "val", "group_id": "P1",
                               "verse_structure": "shatrayn"},
                              {"poem_id": "P2", "poet": "x", "book_id": "BK", "source_ref": "r", "split": "val", "group_id": "P2",
                               "verse_structure": "mashtour"}])
    jl(ds01 / "id_map.jsonl", [])
    wb = Workbook()
    ws = wb.active
    ws.title = "val"
    ws.append(HEAD)
    good = moving(2, 2, 3, 2, 2, 3, 2, 2, 3)
    for h in hems[:6]:
        row = dict.fromkeys(HEAD)
        row.update(hemistich_id=h["hemistich_id"], poem_id=h["poem_id"], original_text=h["original_text"],
                   reading=good if h["hemistich_id"] != "P1_3_A" else moving(2, 3, 3, 2), reading_status="draft", marks_source="hand")
        ws.append([row[c] for c in HEAD])
    p = wb.create_sheet("poems")
    p.append(["poem_id", "split"])
    p.append(["P1", "val"])
    wb.save("book.xlsx")
    return {"xlsx": "book.xlsx", "out": str(out), "ds01": str(ds01)}


def run_all(w):
    sync.pull(w["xlsx"], w["out"], w["ds01"])
    sync.scan_all(w["out"], w["ds01"])


def test_pull_makes_owner_readings_drafts(world):
    rows = sync.pull(world["xlsx"], world["out"], world["ds01"])
    assert {r["source"] for r in rows} == {"owner"} and {r["status"] for r in rows} == {"draft"}
    assert rows[0]["author_or_model"] == "hand" and rows[0]["reading_id"].endswith("~owner")


def test_pull_keeps_created_at_and_other_sources(world):
    rows = sync.pull(world["xlsx"], world["out"], world["ds01"])
    first = {r["reading_id"]: r["created_at"] for r in rows}
    extra = {**rows[0], "reading_id": "P1_1_S~expert", "source": "expert", "text": "ببب"}
    jl(os.path.join(world["out"], "readings.jsonl"), rows + [extra])
    again = sync.pull(world["xlsx"], world["out"], world["ds01"])
    assert {r["reading_id"]: r["created_at"] for r in again if r["source"] == "owner"} == first
    assert any(r["source"] == "expert" for r in again)


def test_disputed_flag_becomes_status(world):
    wb = load_workbook(world["xlsx"])
    wb["val"].cell(2, HEAD.index("disputed") + 1).value = "نعم"
    wb.save(world["xlsx"])
    rows = sync.pull(world["xlsx"], world["out"], world["ds01"])
    assert [r["status"] for r in rows].count("disputed") == 1


def test_precedence_expert_confirmed_beats_owner_draft():
    owner = {"hemistich_id": "h", "source": "owner", "status": "draft", "text": "a"}
    expert = {"hemistich_id": "h", "source": "expert", "status": "confirmed", "text": "b"}
    llm = {"hemistich_id": "h", "source": "llm_draft", "status": "draft", "text": "c"}
    assert sync.chosen_readings([llm, owner, expert])["h"] is expert
    assert sync.chosen_readings([llm, owner])["h"] is owner


def test_export_uses_confirmed_readings_only(world):
    run_all(world)
    sync.export(world["out"], world["ds01"])
    ex = os.path.join(os.path.dirname(world["out"]), "exports")
    assert os.path.getsize(os.path.join(ex, "train_seq2seq.jsonl")) == 0
    assert json.load(open(os.path.join(ex, "lexicon_variants.json"))) == {}
    master = [json.loads(l) for l in open(os.path.join(ex, "poems_master.jsonl"))]
    m = {p["poem_id"]: p for p in master}
    assert m["P2"]["verses"][0]["ajuz"] is None and m["P2"]["verses"][0]["is_mashtour_full_bayt"] is True
    assert m["P1"]["verses"][0]["sadr"]["khalili"] == "/0/0//0" * 2 + "/0/0//0" and "numeric_2_3" not in m["P1"]["verses"][0]["sadr"]


def test_train_rows_have_no_blueprint_meter_locks_or_sub_dialect(world):
    run_all(world)
    sync.export(world["out"], world["ds01"], include_drafts=True)
    rows = [json.loads(l) for l in open(os.path.join(os.path.dirname(world["out"]), "exports", "train_seq2seq.jsonl"))]
    assert rows and set(rows[0]) == {"hemistich_id", "input_line", "context_before", "context_after", "target", "reading_status"}


def test_letter_map_points_into_the_book():
    assert sync.letter_map("ببب", "بَبَبْ") == {0: 0, 2: 1, 4: 2}


def test_kasr_span_is_in_original_text_characters():
    reading = "بَبْ بَبْ"                                         # letters at 0, 2 | 5, 7 ; the book has them at 0, 1 | 3, 4
    assert sync.original_span("بب بب", reading, [5, 9]) == [3, 5]


def test_expert_marks_are_kept_but_never_scanned_or_chosen(world):
    wb = load_workbook(world["xlsx"])
    ws = wb["val"]
    ws.cell(1, len(HEAD) + 1).value = "reading_expert"
    ws.cell(2, len(HEAD) + 1).value = "بَبْ ب"                         # the expert's partial marks for P1_1_S
    wb.save(world["xlsx"])
    rows = sync.pull(world["xlsx"], world["out"], world["ds01"])
    exp = [r for r in rows if r["source"] == "expert_marks"]
    assert len(exp) == 1 and exp[0]["author_or_model"] == "Bu Nasser" and exp[0]["status"] == "draft"
    assert sync.chosen_readings(rows)["P1_1_S"]["source"] == "owner"
    sync.scan_all(world["out"], world["ds01"])
    assert not any(r["reading_id"].endswith("~expert_marks") for r in map(json.loads, open(os.path.join(world["out"], "scans.jsonl"))))
    chk = [json.loads(l) for l in open(os.path.join(world["out"], "expert_check.jsonl"))]
    assert chk[0]["hemistich_id"] == "P1_1_S" and chk[0]["agree"] >= 1
    assert sync.pull(world["xlsx"], world["out"], world["ds01"])        # a second pull keeps it
    assert sum(r["source"] == "expert_marks" for r in sync.read_jsonl(os.path.join(world["out"], "readings.jsonl"))) == 1


def test_expert_check_compares_only_letters_the_expert_marked():
    r = sync.expert_check("بَبِب بُ", "بَبْب ب")
    assert r == {"differ": 1, "owner_unmarked": 0, "agree": 1, "at": [1]}
    r = sync.expert_check("بب", "بَب")
    assert r["owner_unmarked"] == 1 and r["differ"] == 0 and r["at"] == [0]
    assert sync.expert_check("بَب", "بب") == {"differ": 0, "owner_unmarked": 0, "agree": 0, "at": []}


def test_expert_column_is_placed_right_after_reading_and_moves_everything_with_it():
    wb = Workbook()
    ws = wb.active
    ws.append(["hemistich_id", "reading", "disputed", "note", "tail", "reading_expert"])
    ws.append(["h1", "r1", "نعم", "n1", "t1", "e1"])
    ws.append(["h2", "r2", None, "n2", "t2", None])
    ws.column_dimensions["C"].width = 8
    ws.column_dimensions["D"].width = 24
    ws.auto_filter.ref = "A1:E3"
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type="list", formula1='"نعم"')
    dv.add("C2:C3")
    ws.add_data_validation(dv)
    assert sync.place_expert_column(ws) == 3
    assert [c.value for c in ws[1]] == ["hemistich_id", "reading", "reading_expert", "disputed", "note", "tail"]
    assert [c.value for c in ws[2]] == ["h1", "r1", "e1", "نعم", "n1", "t1"]
    assert ws.column_dimensions["D"].width == 8 and ws.column_dimensions["E"].width == 24
    assert str(ws.data_validations.dataValidation[0].sqref) == "D2:D3" and ws.auto_filter.ref == "A1:F3"
    assert sync.place_expert_column(ws) == 3                               # idempotent


def test_expert_column_is_created_when_missing():
    wb = Workbook()
    ws = wb.active
    ws.append(["hemistich_id", "reading", "disputed"])
    ws.append(["h1", "r1", None])
    assert sync.place_expert_column(ws) == 3
    assert [c.value for c in ws[1]] == ["hemistich_id", "reading", "reading_expert", "disputed"]


def test_unedited_expert_copy_is_not_an_owner_reading():
    v = {"marks_source": sync.EXPERT_COPY, "reading": "ab", "reading_expert": "ab"}
    assert sync.is_expert_copy(v)
    assert not sync.is_expert_copy({**v, "reading": "abc"})           # the owner edited it
    assert not sync.is_expert_copy({**v, "marks_source": "hand"})     # or took it over


def test_unchanged_prefill_is_not_the_owners_until_she_changes_or_confirms_it():
    v = {"reading": "ab", "reading_suggested": "ab", "marks_source": "llm-fewshot:m", "reading_status": "draft"}
    assert sync.is_unchanged_prefill(v)
    assert not sync.is_unchanged_prefill({**v, "reading": "abc"})                    # changed: hers
    assert not sync.is_unchanged_prefill({**v, "reading_status": "confirmed"})       # confirmed: hers
    assert not sync.is_unchanged_prefill({**v, "marks_source": "hand"})              # typed by hand, same as the draft: hers
    assert not sync.is_unchanged_prefill({**v, "reading": ""})


def test_reading_with_an_unmarked_inner_letter_is_flagged():
    assert sync.has_unmarked("بتَ")
    assert not sync.has_unmarked("بَتَ")


def test_split_shadda_writes_doubled_letters():
    from ds03_sync import split_shadda
    assert split_shadda("بَّ") == "بْبَ"
    assert split_shadda("بَّ") == split_shadda("بَّ")      # shadda before or after the vowel
    assert split_shadda("بّ") == "بْبْ"                      # no vowel: both sākin
    assert split_shadda("بَا") == "بَا"                      # nothing to split


def test_scan_v3_verdicts_and_no_2_3_fields(world):
    run_all(world)
    out = world["out"]
    v = {r["hemistich_id"]: r for r in map(json.loads, open(os.path.join(out, "verdicts.jsonl")))}
    assert v["P1_1_S"]["wazn"] == "salim" and v["P1_2_A"]["wazn"] == "salim"
    # the odd line is a kasr CANDIDATE for the owner's review (never an edit); P1_3_A has another Khalili string
    assert v["P1_3_A"]["wazn"] == "kasr" and v["P1_3_A"]["status"] == "review" and v["P1_3_A"]["kasr_spans"]
    assert all(r["origin"] == "engine" for r in v.values())
    scans = [json.loads(l) for l in open(os.path.join(out, "scans.jsonl"))]
    assert all("sounds_2_3" not in r and "pattern" not in r and "fits_blueprint" not in r for r in scans)
    labels = list(sync.csv.DictReader(open(os.path.join(out, "poem_labels.csv"), encoding="utf-8")))
    assert "pattern" not in labels[0] and labels[0]["poem_id"] == "P1"


def test_llm_drafts_are_not_scanned(world):
    wb = load_workbook(world["xlsx"])
    ws = wb["val"]
    ws.append([None] * len(HEAD))
    for k, val in dict(hemistich_id="P1_4_S", poem_id="P1", original_text="ببب", reading_suggested=moving(2, 2, 3),
                       marks_source="llm").items():
        ws.cell(ws.max_row, HEAD.index(k) + 1).value = val
    wb.save(world["xlsx"])
    jl(os.path.join(world["ds01"], "hemistichs.jsonl"),
       [json.loads(l) for l in open(os.path.join(world["ds01"], "hemistichs.jsonl"))]
       + [{"hemistich_id": "P1_4_S", "poem_id": "P1", "bayt_no": 4, "position": "sadr", "original_text": "ببب"}])
    run_all(world)
    for name in ("scans.jsonl", "verdicts.jsonl", "hemistich_labels.jsonl"):
        assert "P1_4_S" not in {r["hemistich_id"] for r in map(json.loads, open(os.path.join(world["out"], name)))}


def test_refresh_writes_only_the_script_columns_and_keeps_owner_fields(world):
    run_all(world)
    ws0 = load_workbook(world["xlsx"])["val"]
    head0 = [c.value for c in ws0[1]]
    owner_before = {r[head0.index("hemistich_id")]: (r[head0.index("reading")], r[head0.index("marks_source")]) for r in ws0.iter_rows(min_row=2, values_only=True)}
    sync.refresh(world["xlsx"], world["out"], world["ds01"])
    ws = load_workbook(world["xlsx"])["val"]
    head = [c.value for c in ws[1]]
    assert "khalil_seq" not in head and "sounds_2_3" not in head and "edits" in head and head[-len(sync.SCAN_COLS):] == list(sync.SCAN_COLS)
    rows = {r[head.index("hemistich_id")]: dict(zip(head, r)) for r in ws.iter_rows(min_row=2, values_only=True)}
    assert {h: (r["reading"], r["marks_source"]) for h, r in rows.items()} == owner_before
    assert all(r["khalili_divided"] and r["verdict"] for r in rows.values())
    assert all(r["khalili_divided"].count("|") == len(r["feet"].split("|")) - 1 for r in rows.values())
    assert rows["P1_3_A"]["verdict"] != "سليم" and rows["P1_1_S"]["fit"] == "strict"
