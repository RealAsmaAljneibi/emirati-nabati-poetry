#!/usr/bin/env python3
"""
check_reading_conventions.py - flag typing slips in the owner's phonetic `reading` (docs/conventions/reading-marking.md).

It flags only two things and never judges a pronunciation choice:
  1. a consonant with no mark (fatha, damma, kasra, tanween, sukun; a shadda needs its vowel);
     the long-vowel letters ا و ي ى (rule 3) and the last letter of a word (rule 10, sakin by default in the
     Emirati dialect) are exempt, with or without a sukun;
  2. a forbidden character: tatweel, a hyphen or dash, a Latin letter, a digit, or any other character that is
     not an Arabic letter, an Arabic mark, a space or a quotation mark (names keep their quotation marks).

Usage: python pipeline/check_reading_conventions.py [--xlsx data/ds03/owner/prosodic_emirati_pronunciation.xlsx] [--sheet val ...]
Exit status 1 when any row is flagged.
"""
import argparse
import re
import sys
import unicodedata

import ds03_states as d

HYPHENS = set("-‐‑‒–—―−­")
LATIN = re.compile(r"[A-Za-zÀ-ɏ]")
DIGIT = re.compile(r"[0-9٠-٩۰-۹]")


def check(reading):
    """-> list of problems (empty = the reading follows the conventions)."""
    text = unicodedata.normalize("NFC", reading or "")
    problems = []
    for i, ch in enumerate(text):
        if ch == d.TATWEEL:
            problems.append(f"tatweel at {i}")
        elif ch in HYPHENS:
            problems.append(f"hyphen at {i}")
        elif LATIN.match(ch):
            problems.append(f"Latin letter {ch!r} at {i}")
        elif DIGIT.match(ch):
            problems.append(f"digit {ch!r} at {i}")
        elif not (ch in d.LETTERS or ch in d.MARKS or ch in d.QUOTES or ch.isspace()):
            problems.append(f"character {ch!r} at {i}")
    if problems:
        return problems                      # the letters cannot be read reliably until these are fixed
    final = d.word_final_indices(text)
    for letter, marks, i in d.units(text):
        if letter in d.SAKIN_BY_DEFAULT or letter == "آ" or i in final:
            continue
        if not (marks & (d.VOWELS | d.TANWEEN | {d.SUKUN})):
            problems.append(f"{letter} at {i}: no mark" if d.SHADDA not in marks else f"{letter} at {i}: shadda without a vowel")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default="data/ds03/owner/prosodic_emirati_pronunciation.xlsx")
    ap.add_argument("--sheet", nargs="*", default=["val", "test"])
    a = ap.parse_args()
    from openpyxl import load_workbook
    wb = load_workbook(a.xlsx, read_only=True)
    n = bad = 0
    for sheet in a.sheet:
        rows = list(wb[sheet].values)
        col = {h: i for i, h in enumerate(rows[0])}
        for r in rows[1:]:
            if not (r[col["reading"]] or "").strip():
                continue
            n += 1
            problems = check(r[col["reading"]])
            if problems:
                bad += 1
                print(f"{r[col['hemistich_id']]}: " + "; ".join(problems))
    print(f"{n} readings checked, {bad} flagged")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
