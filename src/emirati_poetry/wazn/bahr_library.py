"""
bahr_library.py - the baḥr forms. Each form: form_id, bahr, tarooq, tafilat (labels), khalili, meter_category,
bayt_form and rhyme_structure constraints, source. Sources: BN-N pp.13-14 (v3 §8.2), the earlier guideline buḥūr after the
§8.4 re-check (R1/R2 and the §7 labels), and the book meter السجع (allowed by the owner, 3 Nov 2026). Shared
templates (v3 §8.3) are decided in match.py by rhyme structure and bayt form.
"""
from . import phonotactics, tafilat as tf

BN, GUIDE, BOOK = "BN-N", "guideline", "book S1 (allowed by the owner)"
BNR6 = "BN-R 6 Nov 2026"
_P = lambda s: s.split()

# (form_id, bahr, tarooq, tafilat, source, extra)   extra: {"rhyme": ..., "bayt_form": [...]}
_ROWS = [
    ("1a", "الهلالي", "تام", _P("فعولن مفاعيلن فعولن مفاعيلن"), BN + " p.13", {"shared": "hilali_manquus"}),
    ("1b", "الهلالي", "الشائع", _P("فعولن مفاعيلن فعولن متفعلن"), BN + " p.13", {}),
    ("2", "المنكوس", "تام", _P("فعولن مفاعيلن فعولن مفاعيلن"), BN + " p.13", {"shared": "hilali_manquus", "rhyme": "madmouma"}),
    ("3", "المسحوب", None, _P("مستفعلن مستفعلن فاعلاتن"), BN + " p.13", {}),
    ("4", "الصخري", None, _P("مفاعيلن مفاعيلن فعولن"), BN + " p.13", {}),
    ("5a", "الهجيني", "الطويل (تام)", _P("مستفعلن فاعلن مستفعلن فاعلن"), BN + " p.13", {}),
    ("5b", "الهجيني", "الطويل (الشائع)", _P("مستفعلن فاعلن مستفعلن فاعل"), BN + " p.13", {}),
    # Bu Nasser, 6 Nov 2026 (Asma's note on MIT-0090): the three-foot الهجيني, مستفعلن فاعل(ن) مستفعلن; the ṭārūq name is open
    ("5c", "الهجيني", None, _P("مستفعلن فاعلن مستفعلن"), BNR6, {}),
    ("5d", "الهجيني", None, _P("مستفعلن فاعل مستفعلن"), BNR6, {}),
    ("6", "الونة", "الهوبال", _P("مستفعلن مستفعل"), BN + " p.13", {"shared": "taghrouda_wanna", "bayt_form": ["mathluth"]}),
    ("7a", "الردح", "الممدود", _P("مستفعلن مستفعلن فا"), BN + " p.14", {}),
    ("7b", "الردح", "الممدود", _P("مستفعلن مستفعلن فاع"), BN + " p.14", {}),
    ("7c", "الردح", "الواقف", _P("فاعلاتن فاعلاتن فا"), BN + " p.14", {}),
    ("8a", "التغرودة", "تامة", _P("مستفعلن مستفعلن"), BN + " p.14", {"shared": "taghrouda_hida", "bayt_form": ["mashtour"], "rhyme": "taghrouda"}),
    ("8b", "التغرودة", "الشائعة", _P("مستفعلن مستفعل"), BN + " p.14", {"shared": "taghrouda_wanna", "bayt_form": ["mashtour"], "rhyme": "taghrouda"}),
    ("9", "الحدا", None, _P("مستفعلن مستفعلن"), BN + " p.14", {"shared": "taghrouda_hida"}),
    ("10", "اللعبوني", None, _P("فاعلاتن فاعلاتن فاعلن"), BN + " p.14", {}),
    ("11", "الشيباني", "اللويحاني", _P("مفاعيلن مفاعيلن مفاعيلن"), BN + " p.14", {}),
    # guideline buḥūr the notes do not cover (re-checked against R1/R2 and the §7 labels)
    ("g1", "الرجز", None, _P("مستفعلن مستفعلن مستفعلن"), GUIDE, {}),
    ("g2", "السريع", None, _P("مستفعلن مستفعلن فاعلن"), GUIDE, {}),
    ("g3", "المجتث", None, _P("مستفعلن فاعلاتن فاعلاتن"), GUIDE, {}),
    ("g4", "الرمل", None, _P("فاعلاتن فاعلاتن فاعلاتن"), GUIDE, {}),
    ("g5", "المديد", None, _P("فاعلاتن فاعلن فاعلاتن فاعلن"), GUIDE, {}),
    ("g6", "المضطرد", None, _P("فاعلاتن مفاعيلن مفاعيلن"), GUIDE, {}),
    ("g7", "المتدارك", None, _P("فاعلن فاعلن فاعلن فاعلن"), GUIDE, {}),
    ("g8", "الممتد", None, _P("فاعلن فاعلاتن فاعلن فاعلاتن"), GUIDE, {}),
    ("g9", "الهزج", None, _P("مفاعيلن مفاعيلن مفاعيلن"), GUIDE, {}),
    ("g10", "المستطيل", None, _P("مفاعيلن فعولن مفاعيلن فعولن"), GUIDE, {}),
    ("g11", "المتقارب", None, _P("فعولن فعولن فعولن فعولن"), GUIDE, {}),
    ("g12", "الخبب", None, _P("فعلن فعلن فعلن فعلن"), GUIDE, {}),
    ("g13", "الهجيني القصير", None, _P("مستفعلن فاعلن فعلن"), GUIDE, {}),
    ("g14", "الهجيني القصير", None, _P("مستفعلن فاعلاتن"), GUIDE, {}),
    ("g15", "مجزوء المديد", None, _P("فاعلاتن فاعلن فاعلاتن"), GUIDE, {}),
    ("b1", "السجع", None, _P("فاعلاتن فاعلاتن فاع"), BOOK + " S1:2722", {}),
]


def _category(labels):
    return "safi" if len(set(labels)) == 1 else "mukhtalit"


FORMS = []
for fid, bahr, tarooq, labels, src, extra in _ROWS:
    k = "".join(tf.khalili_of(x) for x in labels)
    assert not phonotactics.check(k) or all(f["rule"] == "F1" for f in phonotactics.check(k)), (fid, k)
    assert not any(tf.is_removed(x) for x in labels), fid
    FORMS.append({"form_id": fid, "bahr": bahr, "tarooq": tarooq, "tafilat": labels, "khalili": k, "source": src,
                  "meter_category": _category(labels), "bayt_form": extra.get("bayt_form"),
                  "rhyme_structure": extra.get("rhyme"), "shared": extra.get("shared"), "mudhal": False})
# Bu Nasser, 6 Nov 2026 (rule 4): a shaṭr ending in two sākins ends in a taf'īlah with ان / ات. Every listed form therefore has a
# extended (مذال) form whose last foot carries the extra sākin (مستفعلن -> مستفعلان, فاعلاتن -> فاعلاتان, فا -> فاع ...), form_id "<id>+",
# unless the notes already list that string as a form of its own (7a فا -> 7b فاع).
_listed = {f["khalili"] for f in FORMS}
for f in list(FORMS):
    last = tf.mudhal_of(f["tafilat"][-1])
    if last and f["khalili"] + "0" not in _listed:
        FORMS.append({**f, "form_id": f["form_id"] + "+", "tafilat": f["tafilat"][:-1] + [last], "khalili": f["khalili"] + "0",
                      "source": f["source"] + "; مذال: " + BNR6, "mudhal": True})
BY_ID = {f["form_id"]: f for f in FORMS}
BY_KHALILI = {}
for _f in FORMS:
    BY_KHALILI.setdefault(_f["khalili"], []).append(_f)


def pure(label, n):
    """a pure baḥr: one basic taf'ila repeated n times (n comes from the poem). -> form dict (form_id "pure-<label>-<n>")."""
    k = tf.khalili_of(label) * n
    return {"form_id": f"pure-{label}-{n}", "bahr": None, "tarooq": None, "tafilat": [label] * n, "khalili": k,
            "source": "v3 §8.1 (pure baḥr)", "meter_category": "safi", "bayt_form": None, "rhyme_structure": None, "shared": None}


def forms_for(khalili):
    return BY_KHALILI.get(khalili, [])


def same_bahr(f1, f2):
    """are two forms forms of one baḥr? (1a/1b الهلالي, 5a-5d الهجيني, 7a/7b/7c الردح, 8a/8b التغرودة, a form and its extended (مذال) form, same name otherwise)"""
    fam = lambda f: {"المنكوس": "الهلالي"}.get(f["bahr"], f["bahr"])
    return fam(f1) == fam(f2) and f1["bahr"] is not None
