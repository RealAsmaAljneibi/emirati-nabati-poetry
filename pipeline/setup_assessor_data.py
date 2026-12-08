#!/usr/bin/env python3
"""
setup_assessor_data.py - puts the assessor copy of the data (Google Drive folder named in the report's Deliverables) where the code
expects it, so `make serve` and `make test` run on a fresh clone. The data is shared for assessment only (RIGHTS.md); it never enters git.
Usage: .venv/bin/python pipeline/setup_assessor_data.py <datasets zip> [<reading model zip>]
  - DS01/ DS03/ DS12/ (any case) -> data/ds01/ data/ds03/ data/ds12/
  - models/byt5_reading/ -> data/models/byt5_reading/ (the LoRA reading model)
  - downloads the ByT5 base (Hugging Face basharalrfooh/Fine-Tashkeel) to data/models/fine_tashkeel/ if missing
Existing files are kept unless --force.
"""
import argparse, os, shutil, sys, tempfile, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {"ds01": "data/ds01", "ds03": "data/ds03", "ds12": "data/ds12", "byt5_reading": "data/models/byt5_reading"}


def place(src_root, force):
    moved = []
    for dirpath, dirnames, _ in os.walk(src_root):
        for d in list(dirnames):
            key = d.lower()
            if key in TARGETS:
                dst = os.path.join(ROOT, TARGETS[key])
                src = os.path.join(dirpath, d)
                for sub, _, files in os.walk(src):
                    for f in files:
                        out = os.path.join(dst, os.path.relpath(os.path.join(sub, f), src))
                        if os.path.exists(out) and not force:
                            continue
                        os.makedirs(os.path.dirname(out), exist_ok=True)
                        shutil.copy2(os.path.join(sub, f), out)
                moved.append(f"{os.path.relpath(src, src_root)} -> {TARGETS[key]}")
                dirnames.remove(d)
    return moved


def main(zips, force):
    for z in zips:
        with tempfile.TemporaryDirectory() as tmp:
            zipfile.ZipFile(z).extractall(tmp)
            for line in place(tmp, force):
                print("placed", line)
    base = os.path.join(ROOT, "data/models/fine_tashkeel")
    if not os.path.exists(os.path.join(base, "config.json")):
        from huggingface_hub import snapshot_download
        snapshot_download("basharalrfooh/Fine-Tashkeel", local_dir=base)
        print("downloaded the ByT5 base ->", os.path.relpath(base, ROOT))
    for need in ("data/ds01/export/poems.jsonl", "data/ds03/exports/poems_master.jsonl", "data/models/byt5_reading/adapter_config.json"):
        print(("ok      " if os.path.exists(os.path.join(ROOT, need)) else "MISSING ") + need)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("zips", nargs="+")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    main(a.zips, a.force)
