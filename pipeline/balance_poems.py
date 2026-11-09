#!/usr/bin/env python3
"""
balance_poems.py - poem-level balancing (Asma, 4 Nov 2026, night).

For every poem the class reference is what the engine already uses: Asma's anchors (ورقة المرجع), else the vote over ALL the
poem's ṣadrs / ʿajuz after the two-sākin fold. A class whose reference is not a listed template gets a template *elected*: the
library form that the most lines of the class reach with at most one correction (reported as a suggestion, never written to her
anchors). Then every line that does not fit (kasr, or flagged R1/R2/F1) is searched for the smallest pronunciation correction that
makes it fit, using only moves Asma herself has made this week:
  harakāt   sukūn → kasra (helping vowel), vowel → sukūn, a mark on an unmarked letter                              cost 1
  junction  the learned patterns of rounds 3–4 (vowel shift across the junction, waṣl alif, lone particle, اِ, يَاْ, …)   cost 1
  madd      a madd letter heard short (dropped); the particle فِ heard as فِيْ (no other letter is ever invented)        cost 2
  doubling  a word-final consonant doubled with a kasra (generic form of her D rule)                                 cost 2
Up to three moves (cost ≤ 4); the candidate with the smallest cost wins, strict fit before licence before zihāf. A line is
accepted only if the whole poem, re-scanned with every accepted correction, keeps every line that fitted before. Nothing is
written unless the run is asked to (--apply); the review workbook lists every change with the moves used.
"""
import argparse, collections, datetime, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src")); os.chdir(os.path.dirname(HERE))
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import ds03_sync as sync, ds03_scan_v3 as v3
from emirati_poetry.wazn import engine, bahr_library as lib, match

N = lambda s: unicodedata.normalize("NFC", str(s).strip()) if s is not None else ""
SUK, KAS, FAT, DAM, SHD = "ْ", "ِ", "َ", "ُ", "ّ"
LET = re.compile("[ء-ي]"); MARK = set("ًٌٍَُِّْ")
MADD_OF = {FAT: "ا", DAM: "و", KAS: "ي"}; MADD = set("اويى")
RANK = {"strict": 0, None: 0, "licence": 1, "zihaf": 2}
_V = f"[{KAS}{FAT}{DAM}]"; _C = "[ب-نه-ي]"; _CONS = "[ب-نه]"
_bare = lambda w: re.sub("[ً-ْ]", "", w)
PROSTHETIC = set()   # P24 (Asma, 9 Nov 2026): the word stems she herself writes with a prosthetic اِ (train/val readings only), filled in main()
DOUBLED = set()      # pattern D: word stems she herself writes with a doubled final consonant + kasra (train/val readings only), filled in main()

# Patterns learned from the owner's anchor-sheet edits of 4 Nov 2026 (round 4; METHODOLOGY §3 P-patterns, §11.3). Moved here from the
# retired learn_from_anchors4.py on 9 Nov 2026. Each is a regex over the reading and a replacement; cost 1.
#   S→  «Cْ CِC» → «Cِ CْC»  the vowel moves back across the word junction;  S←  the reverse
#   Y   a final madd يْ/وْ before a word starting with a still letter takes a kasra;  F   a lone still particle فْ/وْ → فِ/وِ
#   H   «أْأَ» written for a long vowel → «اْ»;  W / J2 / J3 / J4  madd or still letter + hamzat al-waṣl: the alif drops, its vowel moves
#   P   a line-initial word that starts with a still letter gets «اِ» (only for a stem in PROSTHETIC: P24)
#   A   an unmarked alif after a fatḥa gets its sukūn;  V   «يَاْ » → «يَ » (vocative shortened)
LEARNED_4NOV = (
    ("S→", re.compile(f"({_CONS}){SUK} ({_C}){KAS}({_C})"), lambda m: f"{m.group(1)}{KAS} {m.group(2)}{SUK}{m.group(3)}"),
    ("S←", re.compile(f"({_CONS}){KAS} ({_C}){SUK}({_C})"), lambda m: f"{m.group(1)}{SUK} {m.group(2)}{KAS}{m.group(3)}"),
    ("Y", re.compile(f"([{KAS}{DAM}])([يو]){SUK} ({_C}){SUK}"), lambda m: f"{m.group(1)}{m.group(2)}{KAS} {m.group(3)}{SUK}"),
    ("F", re.compile(f"(^| )([فو]){SUK} "), lambda m: f"{m.group(1)}{m.group(2)}{KAS} "),
    ("H", re.compile(f"أ{SUK}أ{FAT}"), lambda m: f"ا{SUK}"),
    ("W", re.compile(f"{KAS}ي{SUK} [اأ]{KAS}({_C}){SUK}"), lambda m: f"{KAS} {m.group(1)}{SUK}"),
    ("J2", re.compile(f"({_C}){SUK} [اأ]({_V})({_C}){SUK}"), lambda m: f"{m.group(1)}{m.group(2)} {m.group(3)}{SUK}"),
    ("J3", re.compile(f"({_V}) [اأ]{_V}({_C})"), lambda m: f"{m.group(1)} {m.group(2)}"),
    ("J4", re.compile(f"({_CONS}){SUK} و{DAM}({_C})"), lambda m: f"{m.group(1)}{DAM}و{SUK}{m.group(2)}"),
    ("P", re.compile(f"^({_C}){SUK}"), lambda m: f"ا{KAS}{m.group(1)}{SUK}"),
    ("A", re.compile(f"{FAT}ا(?![ً-ْ])"), lambda m: f"{FAT}ا{SUK}"),
    ("A", re.compile(f"(^| )لا(?![ً-ْ])"), lambda m: f"{m.group(1)}ل{FAT}ا{SUK}"),
    ("V", re.compile(f"(^| )ي{FAT}ا{SUK} "), lambda m: f"{m.group(1)}ي{FAT} "),
)


def learn_doubled(rd, hem, poems):
    """stems of words she writes with a doubled final consonant + kasra (كَمْمِ, عَدْدِ …) in her train/val readings: the stem is the
    word's letters without the doubled copy. Pattern D doubles such a word's final still consonant when it appears single."""
    out = set()
    for h, r in rd.items():
        if poems.get(hem[h]["poem_id"], {}).get("split") == "test":
            continue
        for w in N(r["text"]).split():
            b = _bare(w)
            if len(b) >= 3 and b[-1] == b[-2] and w.endswith(b[-1] + KAS) and b[-1] not in MADD:
                out.add(b[:-1])
    return out


def learned_moves(text):
    """the 4 Nov patterns applied to one reading -> [(name, new_text)]"""
    out, words = [], text.split()
    for i, w in enumerate(words):                                        # D
        b = _bare(w)
        if b in DOUBLED and re.fullmatch(f".*{_C}{SUK}", w) and w[-2] not in MADD:
            out.append(("D", " ".join(words[:i] + [w + w[-2] + KAS] + words[i + 1:])))
    for name, rx, rep in LEARNED_4NOV:
        for m in rx.finditer(text):
            out.append((name, text[:m.start()] + rep(m) + text[m.end():]))
    return [(n, t) for n, t in out if t != text]


def learn_prosthetic(rd, hem, poems):
    """stems (letters only) of words written اِ + consonant + sukūn anywhere in her train/val readings: the dialect words that begin
    with a cluster (اِنْت, اِمْنِل, اِلْيوم, اِعْطاك, اِبْلاك …). A line-initial اِ is proposed only for such a word (P24)."""
    out = set()
    for h, r in rd.items():
        if poems.get(hem[h]["poem_id"], {}).get("split") == "test":
            continue
        for w in N(r["text"]).split():
            if w.startswith("ا" + KAS) and len(w) > 3 and w[3] == SUK:
                out.add(_bare(w[2:]))
    return out


HOLDS_TSV = os.path.join("src", "emirati_poetry", "config", "owner_holds.tsv")


def load_holds():
    """lines whose last engine proposal Asma overturned (re-typed or reverted): her reading stands; balancing never proposes on them again"""
    if not os.path.exists(HOLDS_TSV):
        return {}
    with open(HOLDS_TSV, encoding="utf-8") as f:
        rows = [l.rstrip("\n").split("\t") for l in f if l.strip() and not l.startswith("#")]
    return {r[0]: r[2] if len(r) > 2 else "" for r in rows[1:]}


def prosthetic_ok(text):
    first = text.split()[0] if text.split() else ""
    return first.startswith("ا" + KAS) and _bare(first[2:]) in PROSTHETIC


# moves learned from Asma's own corrections of 9 Nov 2026 (balance workbook of 6 Nov, column "القراءة بعد"; METHODOLOGY §3 P20-P23)
OWNER_MOVES_9NOV = (
    # P20 the vowel moves one letter to the right at the END of a word: …CvCْ -> …CْCv (فَعِلْ -> فَعْلِ, لَجِلْ -> لَجْلِ). Only after a
    # voweled letter (never making a word-initial cluster or splitting a doubled pair), never on two copies of one letter
    ("نقل الحركة داخل الكلمة", 1, re.compile(f"(?<={_V})({_CONS})({_V})({_CONS}){SUK}(?= |$)"),
     lambda m: m.group(0) if m.group(1) == m.group(3) else f"{m.group(1)}{SUK}{m.group(3)}{m.group(2)}"),
    # P21 a word-initial hamza is dropped and its vowel passes to the letter before it, inside a word or across the space
    ("إسقاط الهمزة ونقل حركتها", 1, re.compile(f"({_CONS}){SUK}( ?)أ({_V})"), lambda m: f"{m.group(1)}{m.group(3)}{m.group(2)}"),
    # P22 a word-final consonant doubled, the second with a fatha (her كَمْ -> كَمْمَ), beside the kasra form of 4 Nov
    ("تضعيف آخر الكلمة بفتحة", 2, re.compile(f"({_CONS}){SUK}(?= |$)"), lambda m: f"{m.group(1)}{SUK}{m.group(1)}{FAT}"),
)


def letters(text):
    """-> [(idx, letter, marks)] for every letter in the text"""
    out = []
    for m in LET.finditer(text):
        j = m.end()
        while j < len(text) and text[j] in MARK:
            j += 1
        out.append((m.start(), m.group(), text[m.end():j]))
    return out


def moves(text):
    """-> [(kind, cost, new_text)] one move away from `text`"""
    out = []
    L = letters(text); last = L[-1][0] if L else -1
    for i, (idx, ch, mk) in enumerate(L):
        end = idx + 1 + len(mk)
        nxt = L[i + 1][1] if i + 1 < len(L) else ""
        if SHD in mk or "ً" in mk or "ٌ" in mk or "ٍ" in mk:
            continue
        if ch == "ا":
            continue
        if mk == SUK and ch not in MADD:                                   # sukūn -> kasra
            out.append(("حركة: سكون←كسرة", 1, text[:idx + 1] + KAS + text[end:]))
        elif mk in (FAT, KAS, DAM) and idx != last and nxt != MADD_OF[mk]:  # vowel -> sukūn
            out.append(("حركة: حركة←سكون", 1, text[:idx + 1] + SUK + text[end:]))
        elif mk == "" and ch not in MADD:                                  # unmarked (silent) letter gets a mark
            out.append(("حركة: حرف مهمل←كسرة", 1, text[:idx + 1] + KAS + text[end:]))
            out.append(("حركة: حرف مهمل←سكون", 1, text[:idx + 1] + SUK + text[end:]))
        if mk in (FAT, KAS, DAM):
            if nxt == MADD_OF[mk] and i + 1 < len(L) and L[i + 1][2] == SUK:   # drop the madd (heard short)
                e2 = L[i + 1][0] + 2
                out.append(("مدّ يُسمع قصيرًا", 2, text[:end] + text[e2:]))
            elif ch == "ف" and mk == KAS and text[end:end + 1] == " " and (idx == 0 or text[idx - 1] == " "):   # the particle فِ heard as فِيْ (her edit)
                out.append(("فِ تُسمع فِيْ", 2, text[:end] + "ي" + SUK + text[end:]))
        if mk == SUK and ch not in MADD and (i + 1 == len(L) or text[end:end + 1] == " ") and idx != last:   # double a final consonant
            out.append(("تضعيف آخر الكلمة", 2, text[:end] + ch + KAS + text[end:]))
    for name, new in learned_moves(text):
        if name == "P" and not prosthetic_ok(new):
            continue                                                     # P24: اِ only on a word she herself says with a prosthetic vowel
        out.append((f"نمط {name}", 1, new))
    if text.startswith("و" + SUK):                                       # P19 (9 Nov): an initial still و takes its own vowel, kasra first
        out.append(("واو البداية تُحرَّك (كسرة)", 1, "و" + KAS + text[2:]))
        out.append(("واو البداية تُحرَّك (ضمة)", 1, "و" + DAM + text[2:]))
    for name, cost, rx, rep in OWNER_MOVES_9NOV:
        for m in rx.finditer(text):
            out.append((name, cost, text[:m.start()] + rep(m) + text[m.end():]))
    seen, uniq = {text}, []
    for k, c, t in out:
        if t not in seen:
            seen.add(t); uniq.append((k, c, t))
    return uniq


def dist(a, b):
    if a is None:
        return 99
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


class Fitter:
    def __init__(self, ref, allowed, bahr):
        self.ref, self.allowed, self.bahr = ref, list(allowed or [ref]), bahr
        forms = lib.forms_for(ref) if ref else []
        self.form = (match._primary_first(forms) if forms else [None])[0]

    def check(self, line, text):
        s = engine.scan_line({**line, "reading": text})
        v, _ = engine.verdict(s, self.ref, self.form, self.allowed, self.bahr)
        d = min(dist(s["metrical"], a) for a in self.allowed) if s["metrical"] else 99
        return v, d

    def search(self, line, text, max_cost=4):
        """-> (new_text, [(kind, cost)], reason) or None"""
        v0, d0 = self.check(line, text)
        if v0["wazn"] == "salim":
            return None
        best = None
        frontier = [(text, [], 0, d0)]
        for depth in range(3):
            nxt = []
            for cur, path, cost, d in frontier:
                for kind, c, t in moves(cur):
                    if cost + c > max_cost:
                        continue
                    v, d2 = self.check(line, t)
                    if v["wazn"] == "salim":
                        key = (cost + c, RANK.get(v.get("reason"), 3), len(path) + 1)
                        if best is None or key < best[0]:
                            best = (key, t, path + [(kind, c)], v.get("reason"))
                    elif d2 < d or (d2 == d and c == 1 and depth < 2):
                        nxt.append((t, path + [(kind, c)], cost + c, d2))
            if best:
                return best[1], best[2], best[3]
            nxt.sort(key=lambda x: (x[3], x[2]))
            frontier = nxt[:40]
        return None


def elect(lines_cls, fitter_vote, bahr):
    """a class with no listed-template reference: the library form that most lines reach with ≤ 1 move"""
    lens = sorted(len(l["_k"]) for l in lines_cls if l["_k"]); med = lens[len(lens) // 2] if lens else 0
    cands = [f for f in lib.FORMS if abs(len(f["khalili"]) - med) <= 2]
    best = None
    for f in cands:
        ft = Fitter(f["khalili"], [f["khalili"]], bahr); n = ns = 0
        for l in lines_cls:
            v, d = ft.check(l, l["reading"])
            if v["wazn"] == "salim":
                n += 1; ns += bool(v.get("fit_strict"))
            elif d <= 1 and ft.search(l, l["reading"], max_cost=1):
                n += 1
        key = (n, ns)
        if best is None or key > best[0]:
            best = (key, f)
    return best


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true"); ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--no-zihaf", action="store_true", help="search with the deviation layer off (Asma, 9 Nov 2026: deviation = last priority): lines that fit only through a deviation are searched for a strict or licence fit too")
    ap.add_argument("--tag", default=None, help="marks_source tag for --apply (default owner-balance-<date>)")
    a = ap.parse_args()
    a.tag = a.tag or f"owner-balance-{a.date}"
    if a.no_zihaf:
        from emirati_poetry.wazn import engine
        engine.ZIHAF_LAYER = False
    hem, poems = sync.load_corpus("data/ds01/export")
    excl = v3.load_exclusions()
    rd = {r["hemistich_id"]: r for r in sync.read_jsonl("data/ds03/tables/readings.jsonl") if r["source"] == "owner" and r["hemistich_id"] not in excl}
    anch, _ = v3.load_anchors()
    PROSTHETIC.update(learn_prosthetic(rd, hem, poems)); print("prosthetic stems (train/val):", len(PROSTHETIC))
    DOUBLED.update(learn_doubled(rd, hem, poems)); print("doubled-final stems (train/val):", len(DOUBLED))
    holds = load_holds(); print("owner holds (her reading stands):", len(holds))
    base = v3.scan_poems(rd, hem, poems, set(), anch)
    changes, elected, left = {}, {}, []
    for pid, res in base.items():
        P = res["poem"]; lines = res["lines"]
        sub = {h: r for h, r in rd.items() if hem[h]["poem_id"] == pid}
        fitted = {l["hemistich_id"] for l in lines if l["verdict"]["wazn"] == "salim"}
        by_cls = collections.defaultdict(list)
        for l in lines:
            h = l["hemistich_id"]
            by_cls[l["class"]].append({"id": h, "hemistich_id": h, "position": l["position"], "bayt_no": l["bayt_no"], "reading": N(sub[h]["text"]),
                                       "original": hem[h]["original_text"], "source": "owner", "status": "confirmed", "_k": l.get("khalili_metrical") or l["khalili"], "_v": l["verdict"]})
        fitters = {}
        for cls, ls in by_cls.items():
            ref = P["references"].get(cls); allowed = P["reference_allowed"].get(cls) or ([ref] if ref else [])
            if ref and P["reference_source"].get(cls) != "owner_anchor" and not lib.forms_for(ref):
                e = elect(ls, None, P.get("bahr"))
                if e and e[0][0] > sum(1 for l in ls if l["_v"]["wazn"] == "salim"):
                    elected[(pid, cls)] = (e[1]["form_id"], e[1]["khalili"], " ".join(e[1]["tafilat"]), e[0][0], len(ls), ref)
                    ref, allowed = e[1]["khalili"], [e[1]["khalili"]]
            fitters[cls] = Fitter(ref, allowed, P.get("bahr")) if ref else None
        poem_changes = {}
        for cls, ls in by_cls.items():
            ft = fitters[cls]
            for l in ls:
                if l["hemistich_id"] in fitted and (pid, cls) not in elected:
                    continue
                if l["hemistich_id"] in holds:
                    left.append((pid, l["hemistich_id"], "قراءة أسماء ثابتة (رفضت الاقتراح السابق)")); continue
                if not ft:
                    left.append((pid, l["hemistich_id"], "لا مرجع للصف")); continue
                got = ft.search(l, l["reading"])
                if got and got[0] != l["reading"]:
                    poem_changes[l["hemistich_id"]] = (l["reading"], got[0], got[1], got[2], cls)
                elif l["hemistich_id"] not in fitted:
                    left.append((pid, l["hemistich_id"], l["_v"]["reason"] or l["_v"]["wazn"]))
        # poem-level no-regression: drop changes one by one (largest cost first) until every previously fitting line still fits
        def verify(chg):
            trial = {h: (dict(r, text=chg[h][1]) if h in chg else r) for h, r in sub.items()}
            out = v3.scan_poems(trial, hem, poems, set(), anch)[pid]["lines"]
            return {l["hemistich_id"]: l["verdict"]["wazn"] for l in out}
        while poem_changes:
            vv = verify(poem_changes)
            broken = [h for h in fitted if vv.get(h) != "salim"] + [h for h in poem_changes if vv.get(h) != "salim"]
            if not broken:
                break
            victim = max((h for h in poem_changes if h in broken), key=lambda h: sum(c for _, c in poem_changes[h][2]), default=None)
            if victim is None:
                victim = max(poem_changes, key=lambda h: sum(c for _, c in poem_changes[h][2]))
            left.append((pid, victim, "التصحيح يُخلّ بسطر آخر")); poem_changes.pop(victim)
        changes.update(poem_changes)
    print("changes found:", len(changes), "| moves:", collections.Counter(k for c in changes.values() for k, _ in c[2]).most_common(12))
    print("elected templates:", len(elected), "| left unmapped:", len(left), collections.Counter(r for _, _, r in left).most_common())
    # review workbook
    wb = Workbook(); ws = wb.active; ws.title = "التصحيحات"; ws.sheet_view.rightToLeft = True
    ws.append(["poem_id", "hemistich_id", "الموقع", "القراءة قبل", "القراءة بعد", "الخطوات", "الكلفة", "نوع الموافقة", "ملاحظة أسماء"])
    AR = {"strict": "سليم", None: "سليم", "licence": "سليم برخصة", "zihaf": "سليم بزحاف"}
    for h in sorted(changes, key=lambda h: (hem[h]["poem_id"], h)):
        old, new, path, reason, cls = changes[h]
        ws.append([hem[h]["poem_id"], h, {"sadr": "صدر", "ajuz": "عجز", "line": "مشطور"}[cls], old, new, "؛ ".join(k for k, _ in path), sum(c for _, c in path), AR.get(reason, reason), ""])
    s2 = wb.create_sheet("غير موافق بعد"); s2.sheet_view.rightToLeft = True
    s2.append(["poem_id", "hemistich_id", "القراءة", "السبب"])
    for pid, h, r in sorted(left): s2.append([pid, h, N(rd[h]["text"]), r])
    s3 = wb.create_sheet("قوالب مقترحة"); s3.sheet_view.rightToLeft = True
    s3.append(["poem_id", "الصف", "القالب المقترح", "التفاعيل", "يصل إليه (≤ خطوة)", "من", "مرجع التصويت الحالي"])
    for (pid, cls), (fid, k, tf_, n, tot, ref) in sorted(elected.items()): s3.append([pid, {"sadr": "صدر", "ajuz": "عجز", "line": "مشطور"}[cls], k, tf_, n, tot, ref])
    for sh, widths in ((ws, [11, 15, 7, 42, 42, 36, 6, 12, 24]), (s2, [11, 15, 44, 22]), (s3, [11, 7, 26, 30, 10, 6, 26])):
        for c in sh[1]: c.font, c.fill, c.alignment = Font(bold=True), PatternFill("solid", fgColor="D9E2F3"), Alignment(horizontal="center", wrap_text=True)
        for i, w in enumerate(widths, 1): sh.column_dimensions[get_column_letter(i)].width = w
        for row in sh.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        sh.freeze_panes = "A2"; sh.auto_filter.ref = sh.dimensions
    for row in ws.iter_rows(min_row=2): row[8].fill = PatternFill("solid", fgColor="FFF4CC")
    out = f"data/ds03/owner/DS03_balance_{a.date}.xlsx"; wb.save(out); print("review:", out)
    if not a.apply:
        return
    # whole-corpus guard, then write
    trial = {h: (dict(r, text=changes[h][1]) if h in changes else r) for h, r in rd.items()}
    after = {L["hemistich_id"]: L["verdict"]["wazn"] for r in v3.scan_poems(trial, hem, poems, set(), anch).values() for L in r["lines"]}
    before = {L["hemistich_id"]: L["verdict"]["wazn"] for r in base.values() for L in r["lines"]}
    regress = [h for h in before if before[h] == "salim" and after.get(h) != "salim"]
    assert not regress, regress
    sync.lock_check(sync.XLSX); wbk = load_workbook(sync.XLSX); n = 0
    for sheet in sync.SHEETS:
        w = wbk[sheet]; head = {c.value: c.column for c in w[1] if c.value}
        for row in range(2, w.max_row + 1):
            hid = w.cell(row, head["hemistich_id"]).value
            if hid in changes:
                w.cell(row, head["reading"]).value = changes[hid][1]; w.cell(row, head["marks_source"]).value = a.tag; n += 1
    wbk.save(sync.XLSX); print("written:", n, "| salim after:", sum(1 for v in after.values() if v == "salim"), "of", len(after))


if __name__ == "__main__":
    main()
