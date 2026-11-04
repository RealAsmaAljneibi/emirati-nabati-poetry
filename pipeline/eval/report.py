"""markdown table helpers - every results/*.md is written by code, never by hand"""
import os
from common import ROOT

LABEL = {"reading_exact": "reading exact", "reading_cer": "reading CER", "state_acc": "state acc", "state_macro_f1": "state macro-F1",
         "f1_silent": "F1 silent", "f1_sakin": "F1 sakin", "f1_moving": "F1 moving", "f1_doubled": "F1 doubled",
         "verdict_wazn_acc": "wazn verdict acc", "verdict_qafiya_acc": "qāfiya verdict acc",
         "broken_P": "broken P", "broken_R": "broken R", "broken_F1": "broken F1"}


def cell(t):
    if t is None:
        return "n/a"
    v, lo, hi = t
    return f"{v:.3f}" if lo is None else f"{v:.3f} [{lo:.3f}, {hi:.3f}]"


def table(rows, cols):
    """rows: [(label, {metric: (v, lo, hi)})]"""
    out = ["| set | n lines | " + " | ".join(LABEL.get(c, c) for c in cols) + " |", "|---|---|" + "---|" * len(cols)]
    for lab, m in rows:
        n = m.get("n_lines", (0,))[0] if m else 0
        out.append(f"| {lab} | {int(n)} | " + " | ".join(cell(m.get(c)) for c in cols) + " |")
    return "\n".join(out)


def write(name, text):
    path = os.path.join(ROOT, "results", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text if text.endswith("\n") else text + "\n")
    return path
