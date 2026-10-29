"""Formulaic-phrase candidates: word n-grams used by many distinct poets, from train and val only.

The owner reviews the CSV; approved phrases go one per line into data/config/formulaic_stoplist.approved.txt
(the file the matcher reads). The list is not used until then.
"""
import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from emirati_poetry.data import DS01, load_docs  # noqa: E402
from emirati_poetry.mining import RULE_SPLITS, mine_formulaic  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/interim/formulaic_candidates.csv"))
    ap.add_argument("--min-poets", type=int, default=None)
    a = ap.parse_args()
    docs = load_docs(DS01, splits=RULE_SPLITS)
    rows = mine_formulaic(docs, min_poets=a.min_poets)
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, ["ngram", "distinct_poets", "poems", "example_poems", "approved"])
        w.writeheader()
        w.writerows({**r, "approved": ""} for r in rows)
    print(f"{len(rows)} candidate phrases from {len(docs)} train+val poems -> {a.out}")


if __name__ == "__main__":
    main()
