"""D2: mine heading cue words from the DS01 titles of poems already linked by group_id + link_type.

Reads train and val only. Writes a candidate list for the owner; nothing is approved here. Approved cues go
by hand into src/emirati_poetry/config/exchange_cues.approved.toml.

  python pipeline/mine_exchange_cues.py [--out data/interim/exchange_cue_candidates.csv]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from emirati_poetry.data import DS01, load_docs  # noqa: E402
from emirati_poetry.mining import RULE_SPLITS, mine_cues  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/interim/exchange_cue_candidates.csv"))
    ap.add_argument("--min-linked", type=int, default=2)
    a = ap.parse_args()
    docs = load_docs(DS01, splits=RULE_SPLITS)
    rows = [{"title": d.meta["title"], "link_type": d.meta["link_type"], "split": d.meta["split"]} for d in docs.values()]
    cands = mine_cues(rows, min_linked=a.min_linked)
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, ["word", "in_linked_titles", "linked_total", "in_other_titles", "other_total", "precision", "by_link_type", "approved"])
        w.writeheader()
        for c in cands:
            w.writerow({**c, "by_link_type": json.dumps(c["by_link_type"], ensure_ascii=False), "approved": ""})
    print(f"{len(cands)} candidate cue words from {len(rows)} train+val poems -> {a.out}")


if __name__ == "__main__":
    main()
