"""The mashtour id arithmetic (pipeline/mashtour.py): one bayt per printed line, nothing lost."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import mashtour


def test_set_is_the_four_owner_poems():
    assert mashtour.MASHTOUR_POEMS == {"ZAY-0062", "ZAY-0063", "ZAY-0091", "ZAY-0092"}


def test_old_ids_follow_the_two_by_two_pairing():
    assert [mashtour.old_id("P", n) for n in range(1, 6)] == ["P_1_S", "P_1_A", "P_2_S", "P_2_A", "P_3_S"]


def test_id_map_odd_poem_drops_the_empty_partner():
    m = mashtour.id_map("P", 3)
    assert [r[:2] for r in m] == [("P_1_S", "P_1_M"), ("P_1_A", "P_2_M"), ("P_2_S", "P_3_M"), ("P_2_A", None)]


def test_id_map_even_poem_has_no_dropped_row():
    assert all(new for _, new, _ in mashtour.id_map("P", 4))


def test_lines_of_skips_empty_partner():
    assert mashtour.lines_of([("a", "b"), ("c", "")]) == ["a", "b", "c"]
