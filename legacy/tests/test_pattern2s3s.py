"""src/emirati_poetry/pattern.py - owner ruling 2 (30 Oct 2026). Numbers only: no verse in this file."""
from emirati_poetry import pattern as pt

RAJAZ = (2, 2, 3) * 3                       # الرجز (الحدا)
SARI3 = (2, 2, 3, 2, 2, 3, 2, 3)            # السريع
ODD = (2, 2, 2, 2, 2, 3)                    # in no table
OTHER = (2, 3, 2, 3)


def line(i, pos, seq, votes=True):
    return {"id": i, "position": pos, "sounds": list(seq) if seq else None, "votes": votes}


def poem(sadr, ajuz):
    return [line(f"s{k}", "sadr", s) for k, s in enumerate(sadr)] + [line(f"a{k}", "ajuz", s) for k, s in enumerate(ajuz)]


def test_a_sequence_with_several_valid_divisions_keeps_all_of_them():
    options = pt.tafilat_options((2, 3, 2, 2, 3))
    assert sorted(map(tuple, options)) == [("فاعلاتن", "فاعلن"), ("فاعلن", "مستفعلن")]


def test_group_rules_in_options():
    assert pt.tafilat_options((3, 3, 3, 2)) == [["مفاعلن", "فعولن"]]
    assert pt.tafilat_options((2, 2, 3, 3)) == []                 # a divider is never placed before a 3 in Group 1
    assert pt.tafilat_options((2, 4)) == []


def test_named_meter_cut_comes_first():
    assert pt.tafilat_options(RAJAZ)[0] == ["مستفعلن", "مستفعلن", "مستفعلن"]


def test_same_sequence_everywhere_is_pattern_a():
    r = pt.analyse_poem(poem([RAJAZ] * 3, [RAJAZ] * 3))
    assert r["pattern"] == "A" and r["lines_fitting"] == 6 and not r["provisional"]
    assert r["blueprints"]["sadr"] == r["blueprints"]["ajuz"] == RAJAZ


def test_sadr_one_sequence_ajuz_another_is_pattern_b_with_both_meters():
    r = pt.analyse_poem(poem([RAJAZ] * 3, [SARI3] * 3))
    assert r["pattern"] == "B" and r["lines_fitting"] == 6
    assert r["meters"]["sadr"]["name"] == "الرجز (الحدا)" and r["meters"]["ajuz"]["name"] == "السريع"
    assert pt.meter_label(r, "name") == "الرجز (الحدا) + السريع"


def test_pattern_a_wins_a_tie_and_b_needs_more_matching_lines():
    # 3 lines each, but the best single sequence covers 4 lines and B covers 4 as well -> A
    r = pt.analyse_poem(poem([RAJAZ, RAJAZ, ODD], [RAJAZ, RAJAZ, OTHER]))
    assert r["pattern"] == "A" and r["lines_fitting"] == 4


def test_three_sequences_give_at_most_two_patterns_and_the_rest_depart():
    r = pt.analyse_poem(poem([RAJAZ, RAJAZ, RAJAZ], [SARI3, SARI3, ODD]))
    assert r["pattern"] == "B" and len({tuple(s) for s in r["blueprints"].values()}) == 2
    bad = r["lines"]["a2"]
    assert bad["fits"] is False and bad["tafilat"] is None
    assert bad["departs"] == {"index": 2, "expected": 3, "found": 2}
    # one position, three sequences: still one pattern, the two leftover lines depart
    r = pt.analyse_poem([line("1", "sadr", RAJAZ), line("2", "sadr", RAJAZ), line("3", "sadr", ODD), line("4", "sadr", OTHER)])
    assert r["pattern"] == "A" and [k for k, v in r["lines"].items() if v["fits"] is False] == ["3", "4"]
    assert all(v["departs"] for k, v in r["lines"].items() if v["fits"] is False)


def test_departure_reports_the_first_differing_sound_and_line_ends():
    assert pt.departure([2, 2, 3], [2, 3, 3]) == {"index": 1, "expected": 3, "found": 2}
    assert pt.departure([2, 2], [2, 2, 3]) == {"index": 2, "expected": 3, "found": None}
    assert pt.departure([2, 2, 3, 2], [2, 2, 3]) == {"index": 3, "expected": None, "found": 2}


def test_changing_one_line_changes_only_that_line_unless_the_winner_changes():
    base = poem([RAJAZ] * 4, [RAJAZ] * 4)
    after = poem([RAJAZ] * 4, [RAJAZ] * 3 + [ODD])
    a, b = pt.analyse_poem(base), pt.analyse_poem(after)
    assert a["pattern"] == b["pattern"] == "A"
    changed = [k for k in a["lines"] if a["lines"][k] != b["lines"][k]]
    assert changed == ["a3"]


def test_incomplete_lines_never_vote_but_are_shown():
    lines = poem([RAJAZ, RAJAZ], [RAJAZ]) + [line("x1", "sadr", ODD, votes=False), line("x2", "sadr", ODD, votes=False)]
    r = pt.analyse_poem(lines)
    assert r["blueprints"]["sadr"] == RAJAZ and r["lines"]["x1"]["fits"] is False


def test_lines_without_sounds_are_neither_fit_nor_departure():
    r = pt.analyse_poem(poem([RAJAZ] * 3, [RAJAZ] * 2) + [line("n", "ajuz", None, votes=False)])
    assert r["lines"]["n"]["fits"] is None and r["lines"]["n"]["departs"] is None


def test_mashtour_is_one_pattern_for_all_lines():
    r = pt.analyse_poem([line(str(k), "mashtour", RAJAZ) for k in range(3)], "mashtour")
    assert r["pattern"] == "A" and list(r["blueprints"]) == ["mashtour"] and r["lines_fitting"] == 3


def test_fewer_than_three_read_lines_is_provisional():
    assert pt.analyse_poem(poem([RAJAZ], [RAJAZ]))["provisional"] is True
    assert pt.analyse_poem(poem([RAJAZ] * 2, [RAJAZ]))["provisional"] is False


def test_tie_between_sequences_goes_to_the_higher_ranked_meter():
    r = pt.analyse_poem([line("1", "sadr", ODD), line("2", "sadr", RAJAZ)])
    assert r["blueprints"]["sadr"] == RAJAZ                          # canonical baḥr beats custom at equal count


def test_custom_blueprint_has_a_division_when_one_exists():
    m = pt.meter_of(ODD)
    assert m["category"] == "custom" and m["division"]
    assert pt.meter_of((2, 4, 2))["division"] is None


def test_label_reports_both_when_only_one_position_is_a_named_meter():
    r = pt.analyse_poem(poem([ODD] * 3, [SARI3] * 3))
    assert r["pattern"] == "B" and pt.meter_label(r, "name") == "custom + السريع"
    assert pt.meter_label(pt.analyse_poem(poem([ODD] * 3, [ODD] * 3)), "name") == ""


def test_a_departing_line_keeps_the_poem_cut_as_far_as_it_can():
    options = pt.tafilat_options((2, 2, 3, 2, 3, 2))
    assert pt.closest_option(options, ["مستفعلن", "مستفعلن", "فاعلن"]) == ["مستفعلن", "فاعلاتن"]
    assert pt.closest_option([], ["مستفعلن"]) is None


def test_departing_lines_get_their_own_cut_and_fitting_lines_the_poems():
    a = pt.analyse_poem(poem([RAJAZ, RAJAZ, (2, 2, 3, 2, 3, 2)], [RAJAZ, RAJAZ, RAJAZ]))
    assert a["lines"]["s0"]["tafilat"] == ["مستفعلن"] * 3 and a["lines"]["s0"]["tafilat_line"] is None
    assert a["lines"]["s2"]["tafilat"] is None and a["lines"]["s2"]["tafilat_line"] == ["مستفعلن", "فاعلاتن"]


def test_a_line_licence_lets_a_line_fit_and_is_reported():
    lines = poem([RAJAZ, RAJAZ, (2, 2, 3, 2, 2, 2, 2, 3)], [RAJAZ, RAJAZ, RAJAZ])
    lines[2]["variants"] = [((2, 2, 3, 2, 2, 2, 2, 3), []), (RAJAZ, [{"licence": "two_sukun", "index": 9}])]
    a = pt.analyse_poem(lines)
    assert a["lines"]["s2"]["fits"] is True and a["lines"]["s2"]["licences"][0]["licence"] == "two_sukun"
    assert a["lines"]["s0"]["licences"] == []


def test_the_darb_may_change_between_lines():
    a = pt.analyse_poem(poem([RAJAZ, RAJAZ, (2, 2, 3, 2, 2, 3, 2, 3)], [RAJAZ, RAJAZ, RAJAZ]))
    assert a["lines"]["s2"]["fits"] is True and a["lines"]["s2"]["licences"][-1]["licence"] == "darb"


def test_pattern_b_is_chosen_without_a_penalty_when_sadr_and_ajuz_each_agree():
    a = pt.analyse_poem(poem([RAJAZ, RAJAZ], [OTHER, OTHER]))
    assert a["pattern"] == "B"


def test_the_closing_template_of_the_book_meters():
    assert pt.meter_of((2, 2, 3, 2, 2, 3, 2))["name"] == "الردح"
    assert pt.meter_of((2, 3, 2, 2, 3, 2, 2))["name"] == "السجع"
    assert ["فاع"] not in [o[:1] for o in pt.tafilat_options((2, 2, 2))]       # فاع never opens a cut
