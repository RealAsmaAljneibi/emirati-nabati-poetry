"""
mashtour.py - the poems whose every printed line is a full bayt (البحر المشطور, e.g. the Taghrudah).

Owner ruling (30 Oct 2026): ZAY-0062, ZAY-0063, ZAY-0091 and ZAY-0092 are mashtour. DS01 had paired their
lines into sadr + ajuz (ruling of 27 Oct 2026); that pairing was wrong. Each line is one bayt, position
"mashtour", id {poem}_{n}_M with n = the line's number in the book.

One place for the set and the id arithmetic, shared by extract_poems.py, apply_mashtour.py and the DS03 tables.
"""

MASHTOUR_POEMS = frozenset({"ZAY-0062", "ZAY-0063", "ZAY-0091", "ZAY-0092"})
POSITION = "mashtour"


def lines_of(bayts):
    """[(sadr, ajuz)] as paired by the old ruling -> the printed lines in order, without the empty partner."""
    return [h for pair in bayts for h in pair if h]


def new_id(poem_id, n):
    return f"{poem_id}_{n}_M"


def old_id(poem_id, n):
    """id the n-th printed line had while the lines were paired two by two."""
    return f"{poem_id}_{(n + 1) // 2}_{'S' if n % 2 else 'A'}"


def id_map(poem_id, n_lines):
    """[(old_id, new_id, reason)] for a mashtour poem, including the empty partner row that disappears."""
    rows = [(old_id(poem_id, n), new_id(poem_id, n), "mashtour: each printed line is a bayt (owner, 30 Oct 2026)")
            for n in range(1, n_lines + 1)]
    if n_lines % 2:
        rows.append((old_id(poem_id, n_lines + 1), None, "mashtour: empty partner of the last line, dropped"))
    return rows
