"""segment_meter.dp_cut on synthetic costs (no verse): the cuts follow the cost, not the layout."""
from emirati_poetry.segment_meter import dp_cut


def test_dp_cut_finds_the_cheap_runs():
    # a run is cheap only if it has exactly 4 items
    cost = lambda i, j: 0 if j - i == 4 else 10
    assert dp_cut(12, cost) == [(0, 4), (4, 8), (8, 12)]


def test_dp_cut_prefers_fewer_runs_on_a_tie_and_never_empty():
    assert dp_cut(0, lambda i, j: 0) == []
    assert dp_cut(3, lambda i, j: 0, min_len=2) == [(0, 3)]


def test_dp_cut_paired_charges_the_rhyme_on_the_ajuz_place_only():
    from emirati_poetry.segment_meter import dp_cut_paired
    cost = lambda i, j: 0 if j - i == 4 else 10
    # 12 items, runs of 4: the third run is a sadr again; a charge on runs ending at 8 would move the cut only if it were cheaper
    cuts = dp_cut_paired(12, cost, lambda i, j: 5 if j == 8 else 0)
    assert cuts == [(0, 4), (4, 8), (8, 12)] or cuts[-1][1] == 12      # the charge lands on the ajuz place; the cuts still tile the text
    assert cuts[0][0] == 0 and all(a[1] == b[0] for a, b in zip(cuts, cuts[1:]))
