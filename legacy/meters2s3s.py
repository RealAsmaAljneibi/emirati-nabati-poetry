"""
meters.py - the taf'ilat and the meters of the Expert Rules (docs/knowledge/NABATI_METERS_GUIDELINE.md, sections
3.1 and 3.3-3.5). A test (tests/test_scan.py) compares this table with the guideline file, so a change in the
guideline that is not copied here fails the build.

Every meter carries its source. "Expert Rules" meters must equal the guideline's tables (tests/test_scan.py). Meters from
the books in docs/knowledge/Nabati_Rules_from_Books.md are added with their line reference and stay "awaiting the expert"
until he confirms them (owner, 3 Nov 2026). Where the two disagree, the Expert Rules win.

A meter is a hemistich pattern: the 2s and 3s cut into taf'ilat. For a mashtour poem the pattern is that of the whole
line (one line = one full bayt).
"""

# name -> numeric code (section 3.1). Group 1 starts with 2, Group 2 starts with 3.
TAFILAT = {
    "مستفعلن": (2, 2, 3),
    "فاعلاتن": (2, 3, 2),
    "فاعلن": (2, 3),
    "فعلن": (2, 2),
    "مفعولن": (2, 2, 2),
    "مفاعيلن": (3, 2, 2),
    "فعولن": (3, 2),
    "مفاعلن": (3, 3),
    "فاع": (2,),                  # book S1:2643 / 2722: the closing "فا / فاع" of الردح and السجع; only ever the LAST template
}
GROUP1 = ("مستفعلن", "فاعلاتن", "فاعلن", "فعلن", "مفعولن")        # tried in this order: longest first
GROUP2 = ("مفاعيلن", "فعولن", "مفاعلن")
FINAL_ONLY = ("فاع",)            # never used to cut a sequence except as its last template
BY_CODE = {code: name for name, code in TAFILAT.items()}

TAMM, MUTAFARRI, MAJZU, MASHTOUR, MUBTAKAR = ("bahr_tamm", "wazn_mutafarri", "wazn_majzu", "wazn_mashtour", "wazn_mubtakar")
EXPERT, BOOK_S1 = "Expert Rules", "book S1 (Zayed study), awaiting the expert"

_T = TAFILAT
# (name, category, parent_bahr, [taf'ilat])
_METERS = [
    ("الرجز (الحدا)", TAMM, None, ["مستفعلن", "مستفعلن", "مستفعلن"]),
    ("البسيط (الهجيني)", TAMM, None, ["مستفعلن", "فاعلن", "مستفعلن", "فاعلن"]),
    ("السريع", TAMM, None, ["مستفعلن", "مستفعلن", "فاعلن"]),
    ("المجتث", TAMM, None, ["مستفعلن", "فاعلاتن", "فاعلاتن"]),
    ("الرمل", TAMM, None, ["فاعلاتن", "فاعلاتن", "فاعلاتن"]),
    ("المديد", TAMM, None, ["فاعلاتن", "فاعلن", "فاعلاتن", "فاعلن"]),
    ("المضطرد", TAMM, None, ["فاعلاتن", "مفاعيلن", "مفاعيلن"]),          # the one mixed-group meter
    ("المتدارك", TAMM, None, ["فاعلن", "فاعلن", "فاعلن", "فاعلن"]),
    ("الممتد", TAMM, None, ["فاعلن", "فاعلاتن", "فاعلن", "فاعلاتن"]),
    ("الهزج", TAMM, None, ["مفاعيلن", "مفاعيلن", "مفاعيلن"]),
    ("المستطيل", TAMM, None, ["مفاعيلن", "فعولن", "مفاعيلن", "فعولن"]),
    ("المتقارب", TAMM, None, ["فعولن", "فعولن", "فعولن", "فعولن"]),
    ("الطويل (المنكوس)", TAMM, None, ["فعولن", "مفاعيلن", "فعولن", "مفاعيلن"]),
    ("المسحوب", MUTAFARRI, "السريع", ["مستفعلن", "مستفعلن", "فاعلاتن"]),
    ("الصخري", MUTAFARRI, "الهزج", ["مفاعيلن", "مفاعيلن", "فعولن"]),
    ("اللعبوني", MUTAFARRI, "الرمل", ["فاعلاتن", "فاعلاتن", "فاعلن"]),
    ("الخبب", MUTAFARRI, "المتدارك", ["فعلن", "فعلن", "فعلن", "فعلن"]),
    ("الهلالي", MUTAFARRI, "الطويل (المنكوس)", ["فعولن", "مفاعيلن", "فعولن", "مفاعلن"]),
    ("الهجيني الطويل", MUTAFARRI, "البسيط", ["مستفعلن", "فاعلن", "مستفعلن", "فعلن"]),
    ("الهجيني القصير", MUTAFARRI, "مجزوء البسيط", ["مستفعلن", "فاعلن", "فعلن"]),
    ("الهجيني القصير", MUTAFARRI, "مجزوء البسيط", ["مستفعلن", "فاعلاتن"]),
    ("الشيباني", MUTAFARRI, "الهزج", ["مفاعيلن", "مفاعيلن", "مفاعيلن", "مفاعيلن"]),
    ("مجزوء المديد", MAJZU, "المديد", ["فاعلاتن", "فاعلن", "فاعلاتن"]),
    ("التغرودة", MASHTOUR, "الرجز / الهزج المشطور", ["مستفعلن", "مستفعلن", "مفعولن"]),
    ("وزن مبتكر (زيادة ظاهرة على المتدارك)", MUBTAKAR, "المتدارك", ["مستفعلن", "فاعلن", "فاعلن", "فاعلن", "فاعلن"]),
    ("وزن مبتكر (تحريف داخلي في البسيط)", MUBTAKAR, "البسيط", ["مستفعلن", "فاعلن", "مستفعلن", "مستفعلن", "فاعلن"]),
    ("وزن مبتكر (دمج الممتد التام + مجزوء المديد)", MUBTAKAR, "الممتد + مجزوء المديد",
     ["فاعلن", "فاعلاتن", "فاعلن", "فاعلاتن", "فاعلاتن", "فاعلن", "فاعلاتن"]),
]
# (name, category, parent_bahr, [taf'ilat], source). الونة (مستفعلن فاعلاتن, S1:2665) is the same sequence as the second
# الهجيني القصير form and السامر (فاعلاتن x6 per bayt, S1:~2750) is الرمل per hemistich, so neither adds a row.
_BOOK_METERS = [
    ("الردح", MUTAFARRI, "السريع", ["مستفعلن", "مستفعلن", "فاع"], "S1:2643"),
    ("السجع", MUTAFARRI, "الردح", ["فاعلاتن", "فاعلاتن", "فاع"], "S1:2722"),
]


def _flat(names):
    return tuple(n for t in names for n in _T[t])


METERS = [{"name": n, "category": c, "parent_bahr": p, "tafilat": t, "templates": tuple(_T[x] for x in t), "flat": _flat(t),
           "source": EXPERT} for n, c, p, t in _METERS]
METERS += [{"name": n, "category": c, "parent_bahr": p, "tafilat": t, "templates": tuple(_T[x] for x in t), "flat": _flat(t),
            "source": f"{BOOK_S1}, {ref}"} for n, c, p, t, ref in _BOOK_METERS]
BY_FLAT = {}
for _m in METERS:
    assert _m["flat"] not in BY_FLAT, f"two meters share the sequence {_m['flat']}"
    BY_FLAT[_m["flat"]] = _m
