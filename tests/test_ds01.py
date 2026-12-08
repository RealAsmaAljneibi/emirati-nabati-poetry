"""Checks on the DS01 extraction output (data/ds01/DS01_poems.xlsx, produced by `make extract`).

DS01 is git-ignored; these tests skip when it has not been generated.
"""
import re
from pathlib import Path

import openpyxl
import pytest

import check_counts
import extract_poems

ROOT = Path(__file__).resolve().parents[1]
DS01 = ROOT / "data/ds01/DS01_poems.xlsx"
SPEC = ROOT / "docs/inputs/Emirati_Poetry_Datasets_Spec3.xlsx"
RIGHTS = ROOT / "RIGHTS.md"

needs_ds01 = pytest.mark.skipif(not DS01.exists(), reason="run `make extract` first")


@pytest.fixture(scope="module")
def ds01():
    wb = openpyxl.load_workbook(DS01, read_only=True)
    out = {}
    for name in ("poems", "hemistichs", "extraction_log"):
        rows = list(wb[name].values)
        out[name] = [dict(zip(rows[0], r)) for r in rows[1:]]
        out[name + "_cols"] = list(rows[0])
    return out


def spec_columns(table):
    ws = openpyxl.load_workbook(SPEC)["DS01 Poem corpus"]
    cols = []
    for t, col, _type, req, *_ in ws.iter_rows(min_row=16, values_only=True):
        if t == table and col:
            cols.append((col, req))
    return cols


@needs_ds01
def test_poems_columns_match_spec(ds01):
    # verse_structure is derived in the JSONL export (export_ds01.py), not a column of the workbook
    spec = [c for c, _ in spec_columns("poems.jsonl") if c != "verse_structure"]
    assert ds01["poems_cols"] == spec


@needs_ds01
def test_hemistich_columns_match_spec(ds01):
    spec = spec_columns("hemistichs.jsonl")
    required = {c for c, req in spec if req != "Auto"}
    allowed = {c for c, _ in spec}
    got = set(ds01["hemistichs_cols"])
    assert required <= got <= allowed  # normalised_text is Auto, filled by the later normaliser


def cleared_sources():
    text = RIGHTS.read_text(encoding="utf-8")
    section = text.split("## Status: all 8 books cleared", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| (BK-\d{3}) \|", section, re.M))


def test_rights_lists_all_eight_books_as_cleared():
    assert cleared_sources() == {f"BK-00{i}" for i in range(1, 9)}


def public_sources():
    text = RIGHTS.read_text(encoding="utf-8")
    section = text.split("## Public sources", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| (PUB-\d{3}) \|", section, re.M))


@needs_ds01
def test_every_row_has_a_cleared_source_id(ds01):
    cleared, public = cleared_sources(), public_sources()
    for row in ds01["poems"]:
        m = re.match(r"(BK-\d{3}|PUB-\d{3})", row["source_ref"] or "")
        assert m, f"{row['poem_id']}: no source id in source_ref {row['source_ref']!r}"
        if m.group(1).startswith("BK-"):
            assert m.group(1) in cleared, f"{row['poem_id']}: {m.group(1)} not cleared in RIGHTS.md"
            assert row["permission"] == "cleared"
        else:
            assert m.group(1) in public, f"{row['poem_id']}: {m.group(1)} not listed as public in RIGHTS.md"
            assert row["permission"] == "public"


@needs_ds01
def test_no_empty_hemistichs_in_complete_poems(ds01):
    flagged = {r["poem_id"] for r in ds01["extraction_log"]}
    bad = [h["hemistich_id"] for h in ds01["hemistichs"]
           if h["poem_id"] not in flagged and not (h["original_text"] or "").strip()]
    assert not bad, f"empty hemistichs in poems with no note in extraction_log: {bad[:10]}"


@needs_ds01
def test_no_review_sheet_and_zayed_one_column(ds01):
    wb = openpyxl.load_workbook(DS01, read_only=True)
    assert "review" not in wb.sheetnames                     # owner finished it: nothing is left pending
    n = {p["poem_id"]: p["n_abyat"] for p in ds01["poems"]}
    # owner ruling (30 Oct 2026): these four are mashtour, each printed line is a full bayt (7, 13, 3, 3 lines)
    for pid, want in (("ZAY-0062", 7), ("ZAY-0063", 13), ("ZAY-0091", 3), ("ZAY-0092", 3)):
        assert n[pid] == want
        assert {h["position"] for h in ds01["hemistichs"] if h["poem_id"] == pid} == {"mashtour"}


@needs_ds01
def test_poem_ids_unique_and_n_abyat_consistent(ds01):
    ids = [p["poem_id"] for p in ds01["poems"]]
    assert len(ids) == len(set(ids))
    per_poem = {}
    for h in ds01["hemistichs"]:
        per_poem[h["poem_id"]] = max(per_poem.get(h["poem_id"], 0), h["bayt_no"])
    for p in ds01["poems"]:
        assert per_poem.get(p["poem_id"], 0) == p["n_abyat"]


@needs_ds01
def test_counts_match_poem_counts_by_book():
    failures = [r for r in check_counts.check() if r[3] == "FAIL"]
    assert not failures, f"run `make check-counts`: {failures}"


# --- pipeline/extract_poems.py helpers (no source books needed) ---
def test_norm_key_ignores_diacritics_and_alef_variants():
    assert extract_poems.norm_key("أَحمَد") == extract_poems.norm_key("احمد")


def test_clean_line_collapses_whitespace_and_fixes_ligature():
    assert extract_poems.clean_line("  اهلل ‏  أكبر ") == "الله أكبر"


def test_split_is_deterministic_and_valid():
    assert extract_poems.assign_split("ZAY-0001") == extract_poems.assign_split("ZAY-0001")
    assert {extract_poems.assign_split(f"k{i}") for i in range(200)} == {"train", "val", "test"}


def test_all_sources_are_cleared():
    assert {c["permission"] for c in extract_poems.SOURCES.values()} == {"cleared"}


@needs_ds01
def test_original_text_is_kept_and_tatweel_only_stripped_in_normalised(ds01):
    for h in ds01["hemistichs"]:
        assert "\u0640" not in (h["normalised_text"] or "")
        assert (h["normalised_text"] or "") == (h["original_text"] or "").replace("\u0640", "")


@needs_ds01
@pytest.mark.parametrize("prefix", ["ZAY", "MIT"])
def test_joined_word_rate_is_low(prefix):
    """Hemistichs with a token of more than 12 letters (tatweel excluded) = words run together."""
    import measure_joined
    n, bad, examples = measure_joined.measure(DS01)[prefix]
    assert bad / n <= 0.01, f"{prefix}: {bad}/{n} hemistichs have joined words, e.g. {examples[:3]}"


# ---------------------------------------------------------------- owner review + text repairs
def test_footnote_markers_split_out():
    import manual_review
    assert manual_review.split_marks("وقفة شجاع ما يحاتي خطرها(1(") == ("وقفة شجاع ما يحاتي خطرها", ["1"])
    assert manual_review.split_marks("النسم ريض((( ") == ("النسم ريض", ["?"])


def test_manual_parse_formats():
    import manual_review
    pairs, _, _ = manual_review.parse("اول صدر ... اول عجز\nثاني صدر ... ثاني عجز")
    assert pairs == [("اول صدر", "اول عجز"), ("ثاني صدر", "ثاني عجز")]
    alt, _, _ = manual_review.parse("يا كاتبي هات السجلات\nدوك القلم واكتب زين\nاكتب وسجل لي ملفات\nو لبو حسن سلامين")
    assert len(alt) == 2 and alt[0][1].startswith("دوك")


def test_vocab_splits_only_known_words():
    import fix_text
    v = fix_text.Vocab()
    v.add("قبل الفجر وانصى قبل الفجر")
    assert v.segment("قبلالفجروانصى") == "قبل الفجر وانصى"
    assert v.segment("قبلالفجروغيرمعروف") is None            # unknown piece: left alone, never guessed


@needs_ds01
def test_owner_transcriptions_survive_extraction():
    """every poem the owner pasted is in DS01 word for word (modulo footnote markers and spacing)"""
    import glob, manual_review
    from openpyxl import load_workbook
    owner = manual_review.load()
    if not owner:
        pytest.skip("no owner transcriptions in data/manual")
    wb = load_workbook(DS01, read_only=True)
    raw = {r[0]: r[9] or "" for r in wb["poems"].iter_rows(values_only=True)}
    dropped = {r[0] for r in wb["manual_applied"].iter_rows(values_only=True) if r[1] == "dropped"}
    for pid, m in owner.items():
        if m["drop"]:
            assert pid in dropped and pid not in raw
        elif m.get("ruling"):                                # an answer in words: no text to compare
            assert any(r[0] == pid and r[1] == "owner ruling" for r in wb["manual_applied"].iter_rows(values_only=True))
        elif pid.startswith("KHA-"):                         # recitations: raw_text is the owner's text as typed
            parts = manual_review.split_exchange(m["text"])
            assert raw[pid] == parts[0][1] and (len(parts) == 1 or raw[f"{pid}-R"] == parts[1][1]), pid
        else:
            import text_fixes
            flat = lambda x: re.sub(r"[\s.]", "", x)
            typed = manual_review.split_marks(m["text"].replace("\n", " "))[0]
            for hid, old_w, new_w, _ in text_fixes.load_fixes():   # the owner's later word fixes apply to the corpus only
                if hid.rsplit("_", 2)[0] == pid and not new_w.startswith(text_fixes.MOVE):
                    typed = text_fixes.fix_text(typed, old_w, new_w)[0]
            assert flat(raw[pid]) == flat(typed), pid


# ---------------------------------------------------------------- footnotes / glossary
def test_footnote_classify_and_terms():
    import footnotes
    assert footnotes.classify('"عمرها" بدلا من "شجرها" في مصادر أخرى.') == "variant"
    assert footnotes.classify("جريدة الاتحاد، عدد 95، 14 أغسطس 2002.") == "citation"
    t = footnotes.split_terms("سلالة كحيلان: سلالة الخيل الأصيلة. -مّدأ الينوب: طويلة الظهر. مقبقب أثرها: يقصد بها صغير.")
    assert [x[0] for x in t] == ["سلالة كحيلان", "مّدأ الينوب", "مقبقب أثرها"]
    assert footnotes.split_terms("بلا نقطتين")[0][0] == ""


@needs_ds01
def test_glossary_rows_are_clean():
    from measure_joined import long_tokens
    wb = openpyxl.load_workbook(DS01, read_only=True)
    gl = list(wb["glossary"].iter_rows(values_only=True))[1:]
    assert len(gl) > 100
    assert all(r[1] for r in gl), "every glossary row has a term"
    assert not [r for r in gl if not r[2] and "meaning missing" not in r[8]], "empty meaning must be flagged"
    assert not [r for r in gl if (long_tokens(r[1] or "") or long_tokens(r[2] or "")) and "joined" not in r[8]], \
        "OCR joined words in the glossary must be flagged, never silently kept"
    assert not [r for r in gl if "0991" in (r[2] or "")], "reversed digits (1990 read as 0991)"
    fn = list(wb["footnotes"].iter_rows(values_only=True))[1:]
    assert sum(1 for r in fn if r[0].startswith("ZAY")) == 262


KDB = ROOT / "data/khaleeji/Khaleeji_originality_db.xlsx"


@needs_ds01
def test_emirati_recitations_in_ds01(ds01):
    kha = [p for p in ds01["poems"] if p["poem_id"].startswith("KHA-")]
    if not kha:
        pytest.skip("extract was run without --khaleeji")
    # 23 Emirati recordings - 4 the owner marked as already in DS01 (Tannaf book) + 1 reply (الرد) of KHA-0076
    assert len(kha) == 20 and all(p["region"] == "UAE" and p["phase1_use"] is False for p in kha)
    gid = {p["poem_id"]: p["group_id"] for p in kha}
    assert "KHA-0034" not in gid and gid["KHA-0042"] == "TAN-0058"   # recording of a book poem: same group
    assert gid["KHA-0076-R"] == gid["KHA-0076"] == "KHA-0076"         # opening poem and its reply: one group


@pytest.mark.skipif(not KDB.exists(), reason="run `make khaleeji` first")
def test_originality_db_same_structure_as_ds01(ds01):
    wb = openpyxl.load_workbook(KDB, read_only=True)
    pcols = list(next(wb["poems"].values))
    assert pcols[:len(ds01["poems_cols"])] == ds01["poems_cols"]
    assert list(next(wb["hemistichs"].values)) == ds01["hemistichs_cols"]
    poems = list(wb["poems"].values)[1:]
    assert len(poems) == 86 and not any(p[5] == "UAE" for p in poems)      # 83 recordings + 3 book poems of non-Emirati poets
    ds01_ids = {p["poem_id"] for p in ds01["poems"]}
    assert not ds01_ids & {p[0] for p in poems}          # no poem in both


def test_ay_terms_only_glosses():
    import footnotes
    assert footnotes.ay_terms("الثبر أي الجزر عكس المد بلهجة سكان الإمارات.") == [("الثبر", "الجزر عكس المد بلهجة سكان الإمارات")]
    assert footnotes.ay_terms("ولم ترد في أي مصدر آخر") == []
    assert footnotes.ay_terms("وعلى أي حال فهي") == []
    assert footnotes.ay_terms("عبدالله البردوني: فنون الأدب الشعبي في اليمن، ص436.") == []


@needs_ds01
def test_every_book_footnote_collected():
    wb = openpyxl.load_workbook(DS01, read_only=True)
    ids = [r[0] for r in list(wb["footnotes"].values)[1:]]
    for pfx, path in (("ZAY", "BK-001/BK001_dirasa-tahliliya-vol2.docx"),) + tuple(
            (p, r) for _, r, p in extract_poems.COMMENTARY_DOCX):
        full = ROOT / "docs/diwans" / path
        if full.exists():
            assert sum(i.startswith(pfx + "-fn-") for i in ids) == len(extract_poems.docx_footnotes(full)), pfx


def test_feature_registry_covers_segments_and_phase1():
    import json
    reg = json.loads((ROOT / "docs/interface/feature_registry.json").read_text(encoding="utf-8"))
    assert [s["id"] for s in reg["segments"]] == [0, 1, 2, 3, 4, 5, 6]
    phase1 = {f["row"] for s in reg["segments"] for f in s["features"] if f["status"] == "phase1"}
    assert phase1 == {6, 7, 8, 12, 16, 59, 60, 61, 71, 72, 74, 85, 86}
    assert all(f["title_ar"] and f["title_en"] for s in reg["segments"] for f in s["features"])


DIALOGUE = ROOT / "data/ds01/DS01_dialogue_links.csv"


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_addressed_poems_open_a_mushakah_and_expect_an_answer():
    import csv
    rows = {r["poem_id"]: r for r in csv.DictReader(open(DIALOGUE, encoding="utf-8"))}
    for pid in ("MIT-0050", "TAN-0033", "TAN-0094", "TAN-0100"):
        r = rows[pid]
        assert r["relationship"] == "initiates_dialogue" and r["addressee"] and r["expected_echo"] == "True"
        assert r["reply_to_poem_id"] == "" and r["addressee"] != r["poet"]


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_dialogue_links_are_consistent():
    import csv
    rows = list(csv.DictReader(open(DIALOGUE, encoding="utf-8")))
    by_id = {r["poem_id"]: r for r in rows}
    assert len(by_id) == len(rows)
    for r in rows:
        if r["partner_in_book"] == "partial":                                # one bayt of the partner sits inside this poem
            assert r["partner_bayts_in_poem"] != "" and r["reply_to_poem_id"] == ""
        if r["relationship"] == "is_reply_to" and r["partner_in_book"] in ("no", "partial"):
            assert r["reply_to_poem_id"] == "" and r["thread_id"] != ""      # answers a poem the book does not print
        elif r["relationship"] == "is_reply_to":
            parent = by_id[r["reply_to_poem_id"]]          # the poem it answers exists, in the same section
            assert parent["section"] == r["section"] and r["thread_id"] != ""
            if r["poem_id"].startswith("ZAY"):
                assert parent["poet_key"] != r["poet_key"] and r["thread_id"] == parent["thread_id"]
        else:
            assert r["reply_to_poem_id"] == ""
        # a linked pair shares rhythm and rhyme by rule: the echo check must never call it copying
        assert (r["thread_id"] != "") == (r["expected_echo"] == "True")


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_dialogue_directions_and_one_answer_each():
    import collections
    import csv
    rows = list(csv.DictReader(open(DIALOGUE, encoding="utf-8")))
    by_id = {r["poem_id"]: r for r in rows}
    zayed = lambda r: r["poet_key"].startswith("زايد")
    rows = [r for r in rows if r["poem_id"].startswith("ZAY")]
    answers = collections.Counter(r["reply_to_poem_id"] for r in rows if r["reply_to_poem_id"])
    assert max(answers.values()) == 1                      # each opening poem has one answer
    for r in rows:
        if r["relationship"] != "is_reply_to":
            continue
        opener = by_id[r["reply_to_poem_id"]]
        if r["exchange_type"] == "mushakah":               # Zayed opens, the other poet answers
            assert zayed(opener) and not zayed(r)
        else:                                              # maraddah: the other poet sends, Zayed answers
            assert zayed(r) and not zayed(opener)
    assert zayed(by_id["ZAY-0062"]) and by_id["ZAY-0063"]["reply_to_poem_id"] == "ZAY-0062"


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_mujarah_links_are_homage_not_reply():
    import csv
    rows = list(csv.DictReader(open(DIALOGUE, encoding="utf-8")))
    by_id = {r["poem_id"]: r for r in rows}
    muj = [r for r in rows if r["relationship"] == "is_mujarah_of"]
    assert muj
    for r in muj:
        original = by_id[r["emulates_poem_id"]]
        assert original["relationship"] in ("has_mujarah", "is_mujarah_of") and original["section"] == r["section"]
        assert r["reply_to_poem_id"] == ""                 # an emulation is not a conversational reply
        assert r["expected_echo"] == "True" and original["expected_echo"] == "True"   # whitelisted: never plagiarism
        assert r["thread_id"] == (original["thread_id"] or original["poem_id"])     # each poem follows the one before it
        assert int(r["poem_id"][4:]) > int(original["poem_id"][4:])


@needs_ds01
def test_zayed_pages_only_where_the_owner_checked_them(ds01):
    import csv
    anchors = {r["poem_id"]: int(r["printed_page"])
               for r in csv.DictReader(open(ROOT / "docs/knowledge/zayed_page_anchors.csv", encoding="utf-8"))}
    got = {p["poem_id"]: p["page_start"] for p in ds01["poems"] if p["poem_id"].startswith("ZAY") and p["page_start"]}
    removed = {"ZAY-0217", "ZAY-0221"}                 # non-Emirati poets, taken out of the corpus on 31 Oct 2026
    assert got == {k: v for k, v in anchors.items() if k not in removed}


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_book_pairs_of_bin_mitrif_and_tannaf_are_next_to_each_other():
    import csv
    rows = list(csv.DictReader(open(DIALOGUE, encoding="utf-8")))
    by_id = {r["poem_id"]: r for r in rows}
    pairs = [r for r in rows if r["poem_id"][:3] in ("MIT", "TAN") and (r["reply_to_poem_id"] or r["emulates_poem_id"])]
    assert len(pairs) >= 15
    for r in pairs:
        first = r["reply_to_poem_id"] or r["emulates_poem_id"]
        assert first[:3] == r["poem_id"][:3] and int(r["poem_id"][4:]) == int(first[4:]) + 1   # printed next to each other
        assert r["expected_echo"] == "True" and by_id[first]["expected_echo"] == "True"
        known_difference = r["poem_id"] in ("MIT-0099", "MIT-0115")      # the book itself notes the rhyme differs
        if r["poet_key"] == by_id[first]["poet_key"] or (r["rhyme_check"] != "same_ending" and not known_difference):
            assert r["needs_review"]                       # anything doubtful is flagged for the owner


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_every_linked_mushakah_and_maradda_names_its_addressee():
    import csv
    rows = list(csv.DictReader(open(DIALOGUE, encoding="utf-8")))
    by_id = {r["poem_id"]: r for r in rows}
    answer_of = {r["reply_to_poem_id"]: r["poem_id"] for r in rows if r["reply_to_poem_id"]}
    for r in rows:
        if r["exchange_type"] not in ("mushakah", "maradda"):
            continue
        partner = r["reply_to_poem_id"] or answer_of.get(r["poem_id"]) or r["follow_up_of_poem_id"]
        if partner:                                        # the poet under the title of the poem printed next to it
            assert r["addressee"] == by_id[partner]["poet"] or r["needs_review"]
        assert r["addressee"] != r["poet"]
    assert by_id["ZAY-0062"]["addressee"] == by_id["ZAY-0063"]["poet"]                 # Zayed opens, the other answers
    assert by_id["ZAY-0063"]["addressee"] == by_id["ZAY-0062"]["poet"]


@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_owner_rulings_on_flagged_zayed_rows():
    import csv
    rows = {r["poem_id"]: r for r in csv.DictReader(open(DIALOGUE, encoding="utf-8"))}
    assert rows["ZAY-0078"]["addressee"] and rows["ZAY-0078"]["reply_to_poem_id"] == ""      # no answer printed
    for later, earlier in (("ZAY-0105", "ZAY-0104"), ("ZAY-0114", "ZAY-0113")):               # sender's second poem
        r = rows[later]
        assert r["follow_up_of_poem_id"] == earlier and r["thread_id"] == rows[earlier]["thread_id"]
        assert r["expected_echo"] == "True" and not r["needs_review"]
    assert rows["ZAY-0193"]["reply_to_poem_id"] == "ZAY-0192" and rows["ZAY-0192"]["exchange_type"] == "mushakah"
    for pid in ("ZAY-0108", "ZAY-0156"):
        assert not rows[pid]["needs_review"]


LINK_TYPES = {"riwaya", "mujarah", "mushakah", "maradda"}        # exactly these four spellings (ADR-0002)


@needs_ds01
def test_no_group_is_split_across_train_val_test(ds01):
    import collections
    splits = collections.defaultdict(set)
    for p in ds01["poems"]:
        splits[p["group_id"]].add(p["split"])
    assert all(len(v) == 1 for v in splits.values()), [g for g, v in splits.items() if len(v) > 1]


@needs_ds01
def test_link_type_only_uses_the_four_values_and_marks_every_grouped_poem(ds01):
    import collections
    size = collections.Counter(p["group_id"] for p in ds01["poems"])
    for p in ds01["poems"]:
        assert p["link_type"] is None or p["link_type"] in LINK_TYPES, (p["poem_id"], p["link_type"])
        assert (size[p["group_id"]] > 1) == (p["link_type"] is not None), p["poem_id"]


@needs_ds01
@pytest.mark.skipif(not DIALOGUE.exists(), reason="run `make dialogue` first")
def test_every_exchange_link_stays_in_one_group_and_keeps_its_own_record(ds01):
    import csv
    group = {p["poem_id"]: p["group_id"] for p in ds01["poems"]}
    ids = [p["poem_id"] for p in ds01["poems"]]
    assert len(set(ids)) == len(ids)                                   # nothing merged: one record per poem
    for r in csv.DictReader(open(DIALOGUE, encoding="utf-8")):
        for k in ("reply_to_poem_id", "emulates_poem_id", "follow_up_of_poem_id"):
            if r[k]:
                assert group[r["poem_id"]] == group[r[k]], (r["poem_id"], r[k])


@needs_ds01
def test_group_id_is_a_member_and_exchange_groups_are_legitimate_similarity(ds01):
    import collections
    members = collections.defaultdict(list)
    for p in ds01["poems"]:
        members[p["group_id"]].append(p)
    for g, ms in members.items():
        assert g in {m["poem_id"] for m in ms}                          # the group id is one member's poem_id
        if len(ms) > 1 and ms[0]["link_type"] != "riwaya":
            assert len({m["link_type"] for m in ms}) == 1               # one type per group
    GROUPS = ROOT / "data/ds01/DS01_groups.csv"
    if GROUPS.exists():
        import csv
        for r in csv.DictReader(open(GROUPS, encoding="utf-8")):
            assert (r["similar_but_legitimate"] == "True") == (r["link_type"] != "riwaya")


@needs_ds01
def test_typed_ds03_poems_keep_their_split(ds01):
    ds03 = ROOT / "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
    if not ds03.exists():
        pytest.skip("no DS03 workbook")
    split = {p["poem_id"]: p["split"] for p in ds01["poems"]}
    rows = list(openpyxl.load_workbook(ds03, read_only=True)["poems"].values)[1:]
    assert all(split[r[0]] == r[1] for r in rows if r[0])


@needs_ds01
def test_every_owner_text_correction_is_in_the_corpus():
    """each row of text_corrections.tsv is applied to DS01 (hemistich, normalised text) and the poem's raw_text keeps the hemistichs in order"""
    import text_fixes
    from openpyxl import load_workbook
    wb = load_workbook(DS01, read_only=True)
    head = [c for c in next(wb["hemistichs"].iter_rows(values_only=True))]
    ix = {c: i for i, c in enumerate(head)}
    text = {r[ix["hemistich_id"]]: r for r in wb["hemistichs"].iter_rows(min_row=2, values_only=True)}
    for hid, old, new, _ in text_fixes.load_fixes():
        if hid not in text:
            continue
        if new.startswith(text_fixes.MOVE):                         # the word now sits at the end of the target hemistich
            assert old in text[new[len(text_fixes.MOVE):]][ix["original_text"]].split()[-1:]
            assert old not in text[hid][ix["original_text"]].split()
        else:
            assert new in text[hid][ix["original_text"]] and new.replace("ـ", "") in text[hid][ix["normalised_text"]], hid
