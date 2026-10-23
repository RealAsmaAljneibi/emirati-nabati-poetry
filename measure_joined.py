"""Joined-word measure: % of hemistichs with a token longer than 12 Arabic letters (tatweel and
diacritics excluded). Usage: python measure_joined.py [DS01.xlsx]"""
import collections, re, sys
import openpyxl

LEN = 12
LETTER = re.compile(r"[ء-يٮ-ۓ]")


def long_tokens(text):
    out = []
    for tok in re.split(r"[\s ]+", text or ""):
        if len(LETTER.findall(tok.replace('\u0640', ''))) > LEN:
            out.append(tok)
    return out


def measure(path="data/processed/DS01_poems.xlsx"):
    wb = openpyxl.load_workbook(path, read_only=True)
    stats = collections.defaultdict(lambda: [0, 0, []])
    for hid, pid, bn, pos, orig, *_ in list(wb["hemistichs"].values)[1:]:
        s = stats[pid[:3]]
        s[0] += 1
        t = long_tokens(orig)
        if t:
            s[1] += 1
            s[2].append((hid, t[0]))
    return stats


if __name__ == "__main__":
    stats = measure(*sys.argv[1:])
    for b, (n, bad, ex) in sorted(stats.items()):
        print(f"{b}: {bad}/{n} = {100*bad/n:.2f}%")
        for hid, t in ex[:5]:
            print("   ", hid, t)
