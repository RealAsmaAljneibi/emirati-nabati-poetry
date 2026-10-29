"""Printed page of the Zayed vol. 2 poems (BK-001).

The Word file has no reliable page numbers: its contents list drifts from the printed book (poem ZAY-0001 is listed
2 pages late, ZAY-0101 6 and ZAY-0227 28). So a page is stored only where the owner has read it in the printed book:
docs/knowledge/zayed_page_anchors.csv (poem_id, printed_page, optional last_page, source). Add rows as the book is
checked; the rest stay empty rather than guessed.
"""
import csv
import os

ANCHORS = "docs/knowledge/zayed_page_anchors.csv"


def anchors(path=ANCHORS):
    """{poem_id: (first printed page, last printed page or None)}"""
    if not os.path.exists(path):
        return {}
    return {r["poem_id"]: (int(r["printed_page"]), int(r["last_page"]) if r["last_page"] else None)
            for r in csv.DictReader(open(path, encoding="utf-8")) if r["printed_page"]}
