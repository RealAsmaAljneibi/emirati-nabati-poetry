"""
fold_tensorboard.py - writes the per-epoch logs of the fold runs to TensorBoard event files (no retraining).
Reads data/reports/folds/byt5_r16_n*_f*_s*.json; writes data/reports/tensorboard/<n>/f<f>_s<seed>/ (git-ignored with data/).
View: .venv/bin/tensorboard --logdir data/reports/tensorboard
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
from torch.utils.tensorboard import SummaryWriter

SRC = os.path.join(ROOT, "data/reports/folds")
OUT = os.path.join(ROOT, "data/reports/tensorboard")


def main():
    n = 0
    for p in sorted(glob.glob(os.path.join(SRC, "byt5_r16_n*_f*_s*.json"))):
        m = re.search(r"_n(\w+)_f(\d)_s(\d)\.json$", p)
        size, f, seed = m.groups()
        d = json.load(open(p, encoding="utf-8"))
        w = SummaryWriter(os.path.join(OUT, f"n{size}", f"f{f}_s{seed}"))
        for r in d["log"]:
            w.add_scalar("train/loss", r["loss"], r["epoch"])
            w.add_scalar("heldout/cer_greedy", r["heldout_cer"], r["epoch"])
        w.add_text("run", f"best epoch {d.get('best_epoch')}, {d.get('seconds', 0):.0f} s", 0)
        w.close(); n += 1
    print(f"{n} runs -> {OUT}")


if __name__ == "__main__":
    main()
