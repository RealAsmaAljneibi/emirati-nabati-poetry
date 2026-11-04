#!/usr/bin/env python3
"""
build_ds12_segmentation.py - DS12 verse segmentation gold -> data/ds12/segmentation.jsonl, columns as in
Emirati_Poetry_Datasets_Spec3.xlsx, sheet "DS12 Segmentation":

  doc_id       = poem_id
  source_type  book | transcript (DS01 "recording" = the owner's transcription of a recording)
  raw_text     DS01 raw_text exactly as copied
  boundaries   [{"offset": n, "type": "hemistich" | "bayt"}], offset = character position where the unit ends
               (exclusive end, in raw_text). A shatrayn bayt gives a hemistich boundary after the sadr, a hemistich
               boundary after the ajuz and a bayt boundary at the same offset as the ajuz end. A mashtour line is a
               full bayt: one bayt boundary, no hemistich boundary.

The offsets are found by reading the DS01 hemistichs in order inside raw_text; a line that cannot be found stops the
build. Derived from DS01: rebuilt any time.

Usage: python pipeline/build_ds12_segmentation.py [--ds01 data/ds01/DS01_poems.xlsx] [--out data/ds12]
"""
import argparse, collections, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from export_ds01 import read_ds01, write_jsonl

SOURCE_TYPE = {"book": "book", "recording": "transcript"}


def build(ds01):
    poems, hems = read_ds01(ds01)
    by = collections.defaultdict(list)
    for h in hems:
        by[h["poem_id"]].append(h)
    docs = []
    for p in poems:
        raw, pos, bounds = p["raw_text"] or "", 0, []
        for h in by[p["poem_id"]]:
            text = h["original_text"] or ""
            i = raw.find(text, pos)
            assert i >= 0, f"{h['hemistich_id']}: not found in raw_text after offset {pos}"
            pos = i + len(text)
            if h["position"] != "mashtour":
                bounds.append({"offset": pos, "type": "hemistich"})
            if h["position"] != "sadr":
                bounds.append({"offset": pos, "type": "bayt"})
        docs.append({"doc_id": p["poem_id"], "source_type": SOURCE_TYPE[p["source_type"]], "raw_text": raw,
                     "boundaries": bounds})
    return docs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--out", default="data/ds12")
    a = ap.parse_args()
    docs = build(a.ds01)
    os.makedirs(a.out, exist_ok=True)
    write_jsonl(os.path.join(a.out, "segmentation.jsonl"), docs)
    print(f"DS12: {len(docs)} documents, {sum(len(d['boundaries']) for d in docs)} boundaries -> {a.out}")
