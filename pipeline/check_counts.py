"""
check_counts.py — compare DS01 poems per book with docs/knowledge/Poem_Counts_by_Book.xlsx.

Expected count = the "Final count used" column of the Summary sheet. Exits 1 on any mismatch
unless an accepted difference is listed in docs/knowledge/count_exceptions.csv
(columns: prefix, ds01_count, expected, reason — the reason must be non-empty, and the
exception only applies while DS01 still has exactly that count).
"""
import csv, os, re, sys, collections
import openpyxl

DS01 = "data/processed/DS01_poems.xlsx"
COUNTS = "docs/knowledge/Poem_Counts_by_Book.xlsx"
EXCEPTIONS = "docs/knowledge/count_exceptions.csv"
# DS01 poem_id prefix -> book id as written in the Summary sheet's first column
PREFIX_BOOK = {"ZAY": "BK-001", "MIT": "BK-007", "TAN": "BK-006", "MAJ": "BK-005"}


def ds01_counts(path=DS01):
    wb = openpyxl.load_workbook(path, read_only=True)
    c = collections.Counter()
    for i, row in enumerate(wb["poems"].values):
        if i and row[0]:
            c[row[0].split("-")[0]] += 1
    return c


def expected_counts(path=COUNTS):
    wb = openpyxl.load_workbook(path, data_only=True)
    out = {}
    for row in wb["Summary"].iter_rows(min_row=2, values_only=True):
        label, final = str(row[0] or ""), str(row[3] or "")
        for prefix, bk in PREFIX_BOOK.items():
            # the BK-001 volume-1 / BK-002 row also mentions BK-001; it has no numeric count
            if bk in label and "BK-002" not in label and re.fullmatch(r"\d+", final.strip()):
                out[prefix] = int(final)
    return out


def load_exceptions(path=EXCEPTIONS):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8", newline="") as f:
        return {r["prefix"]: r for r in csv.DictReader(f)}


def check(ds01=DS01, counts=COUNTS, exceptions=EXCEPTIONS):
    """Returns a list of (prefix, ds01_count, expected, status, note)."""
    got, exp, exc = ds01_counts(ds01), expected_counts(counts), load_exceptions(exceptions)
    rows = []
    for prefix in PREFIX_BOOK:
        g, e = got.get(prefix, 0), exp.get(prefix)
        if e is None:
            rows.append((prefix, g, None, "FAIL", "no expected count found in Summary sheet"))
        elif g == e:
            rows.append((prefix, g, e, "ok", ""))
        else:
            x = exc.get(prefix)
            if x and x.get("reason", "").strip() and int(x["ds01_count"]) == g and int(x["expected"]) == e:
                rows.append((prefix, g, e, "accepted", x["reason"].strip()))
            else:
                rows.append((prefix, g, e, "FAIL", f"differs by {g - e:+d}"))
    return rows


def main():
    rows = check()
    for prefix, g, e, status, note in rows:
        print(f"{PREFIX_BOOK[prefix]} ({prefix}): DS01={g} expected={e} -> {status} {note}")
    bad = [r for r in rows if r[3] == "FAIL"]
    if bad:
        print(f"check-counts FAILED for {len(bad)} book(s)")
        sys.exit(1)
    print("check-counts passed")


if __name__ == "__main__":
    main()
