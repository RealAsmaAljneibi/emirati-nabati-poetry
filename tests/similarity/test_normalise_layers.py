"""Unicode handling of the matching view. Only single words / letter strings here, never verse."""
import random

import pytest

from emirati_poetry.normalise import to_matching_view
from emirati_poetry.normalise import layers as L
from emirati_poetry.normalise.offsetmap import identity


def v(text):
    return identity(text)


def test_l1_tatweel_zero_width_bidi():
    assert L.l1_unicode(v("كــتــاب")).text == "كتاب"
    assert L.l1_unicode(v("ك​ت‪ا⁧ب﻿")).text == "كتاب"


def test_l1_presentation_forms_and_lookalikes():
    assert L.l1_unicode(v("ﻣﺴ")).text == "مس"
    assert L.l1_unicode(v("کتاب")).text == "كتاب"
    assert L.l1_unicode(v("علی")).text == "علي"


def test_l1_digits_and_spaces():
    assert L.l1_unicode(v("٣٤۵")).text == "345"
    assert L.l1_unicode(v("  ا،  ب ؟ ")).text == "ا ب"


def test_l2_diacritics():
    assert L.l2_diacritics(v("كَتَبَ")).text == "كتب"
    assert L.l2_diacritics(v("اٰبۗ")).text == "اب"


def test_l3_folds():
    assert [L.l3_orthography(v(c)).text for c in "أإآٱ"] == ["ا"] * 4
    assert L.l3_orthography(v("ىة")).text == "يه"
    assert L.l3_orthography(v("ىة"), ya="off", ta_marbuta="off").text == "ىة"
    assert L.l3_orthography(v("ي"), ya="to_maksura").text == "ى"
    assert L.l3_orthography(v("ؤئ")).text == "وي"
    assert L.l3_orthography(v("ههههه")).text == "ه"
    assert L.l3_orthography(v("هه")).text == "هه"


def test_l4_is_noop_without_approved_folds():
    assert L.l4_dialect(v("گچ"), {}).text == "گچ"
    out = L.l4_dialect(v("ا بب"), {"words": {"بب": "جد"}, "letters": {}})
    assert out.text == "ا جد" and out.omap[-2:] == (2, 3)  # last char of the folded word still maps to the last original char


def test_layer_order_and_ablation():
    t = "الأَلِــف"
    full, _ = to_matching_view(t)
    no_l3, _ = to_matching_view(t, layers=["L1", "L2"])
    assert full == "الالف" and no_l3 == "الألف"


def test_compact_removes_spaces():
    s, om = to_matching_view("ا ب  ج", layers=["L1", "L5"])
    assert s == "ابج" and om == [0, 2, 5]


def test_view_is_not_the_original_and_original_untouched():
    t = "كــتـاب"
    to_matching_view(t)
    assert t == "كــتـاب"


ALPHABET = list("ابتثجحخدذرزسشصضطظعغفقكلمنهويىةأإؤئء") + ["ـ", "َ", "​", " ", "\n", "٣", "ک", "،"]


@pytest.mark.parametrize("layers", [["L1", "L2", "L3"], ["L1", "L2", "L3", "L5"], ["L3"]])
def test_offset_map_property(layers):
    """Every view slice maps to an original range that, normalised again, gives back exactly that slice."""
    rnd = random.Random(11)
    for _ in range(400):
        text = "".join(rnd.choice(ALPHABET) for _ in range(rnd.randint(1, 40)))
        view, om = to_matching_view(text, layers=layers)
        assert len(view) == len(om)
        assert all(a < b for a, b in zip(om, om[1:])) or all(a <= b for a, b in zip(om, om[1:]))
        if not view:
            continue
        for _ in range(5):
            a = rnd.randrange(len(view))
            b = rnd.randint(a + 1, len(view))
            if " " in (view[a], view[b - 1]):
                continue
            s, e = om[a], om[b - 1] + 1
            assert 0 <= s < e <= len(text)
            again, _ = to_matching_view(text[s:e], layers=layers)
            assert again == view[a:b], (text, layers, a, b)
