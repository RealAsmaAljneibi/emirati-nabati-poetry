"""pipeline/text_fixes.py on synthetic text (letters of no language, no verse)."""
import pytest
from openpyxl import Workbook, load_workbook

import text_fixes as tf

FIX = [("P_1_S", "جدد", "جلدد", "missing letter")]


def ds01():
    wb = Workbook()
    p = wb.active
    p.title = "poems"
    p.append(["poem_id", "raw_text"])
    p.append(["P", "ببب جدد\nببب"])
    h = wb.create_sheet("hemistichs")
    h.append(["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "normalised_text"])
    h.append(["P_1_S", "P", 1, "sadr", "ببب جدد", "ببب جدد"])
    h.append(["P_1_A", "P", 1, "ajuz", "ببب", "ببب"])
    wb.create_sheet("manual_applied").append(["poem_id", "what", "note"])
    return wb


def test_fix_changes_line_normalised_and_raw_text_and_is_logged():
    wb = ds01()
    assert tf.apply_workbook(wb, lambda s: s, FIX) == ["P_1_S"]
    assert wb["hemistichs"]["E2"].value == "ببب جلدد" and wb["hemistichs"]["F2"].value == "ببب جلدد"
    assert wb["hemistichs"]["E3"].value == "ببب"
    assert wb["poems"]["B2"].value == "ببب جلدد\nببب"
    assert wb["manual_applied"].max_row == 2


def test_fix_is_idempotent():
    wb = ds01()
    tf.apply_workbook(wb, lambda s: s, FIX)
    assert tf.apply_workbook(wb, lambda s: s, FIX) == []


def test_a_row_that_does_not_match_stops_the_build():
    with pytest.raises(SystemExit):
        tf.apply_workbook(ds01(), lambda s: s, [("P_1_S", "ززز", "ززلز", "")])


def test_ambiguous_word_is_not_guessed():
    assert tf.fix_text("جدد جدد", "جدد", "جلدد")[1] == "ambiguous"


def test_owner_workbook_is_skipped_while_excel_has_it_open(tmp_path):
    f = tmp_path / "book.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "val"
    ws.append(["hemistich_id", "original_text"])
    ws.append(["P_1_S", "ببب جدد"])
    wb.save(f)
    (tmp_path / "~$book.xlsx").write_text("")
    assert tf.apply_owner_workbook(str(f), FIX) is None
    assert load_workbook(f)["val"]["B2"].value == "ببب جدد"


def test_owner_workbook_is_corrected_when_closed(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    f = tmp_path / "book.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "val"
    ws.append(["hemistich_id", "original_text", "reading"])
    ws.append(["P_1_S", "ببب جدد", "x"])
    wb.save(f)
    assert tf.apply_owner_workbook(str(f), FIX) == ["P_1_S"]
    w = load_workbook(f)["val"]
    assert w["B2"].value == "ببب جلدد" and w["C2"].value == "x"


def test_a_word_in_two_lines_of_the_poem_is_fixed_in_each_line_of_raw_text():
    wb = Workbook()
    p = wb.active
    p.title = "poems"
    p.append(["poem_id", "raw_text"])
    p.append(["P", "ببب ْجدد\nسسس ْجدد"])
    h = wb.create_sheet("hemistichs")
    h.append(["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "normalised_text"])
    h.append(["P_1_S", "P", 1, "sadr", "ببب ْجدد", "ببب ْجدد"])
    h.append(["P_1_A", "P", 1, "ajuz", "سسس ْجدد", "سسس ْجدد"])
    fixes = [("P_1_S", "ْجدد", "جْدد", "mark moved"), ("P_1_A", "ْجدد", "جْدد", "mark moved")]
    assert tf.apply_workbook(wb, lambda s: s, fixes) == ["P_1_S", "P_1_A"]
    assert wb["poems"]["B2"].value == "ببب جْدد\nسسس جْدد"


def test_a_fix_that_extends_the_word_is_not_applied_twice():
    assert tf.fix_text("ببب جددي", "جدد", "جددي") == ("ببب جددي", "already")
