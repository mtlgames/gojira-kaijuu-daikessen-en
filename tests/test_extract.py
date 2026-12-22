"""script/ holds all the text: moves.json gives the original bytes back and covers its ROM range, pictures.json the survey."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import movetext  # noqa: E402
import resources  # noqa: E402
import script  # noqa: E402

ROM = build.SRC.read_bytes()
TABLE = movetext.load_table()
MOVES, PICTURES = script.load(script.MOVES), script.load(script.PICTURES)
SURVEY = (ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")


def raw(entry):
    return script.codes(entry.get("raw") or entry["jp"])


def test_every_line_roundtrips_and_the_range_has_no_gap():
    at = movetext.FIRST
    for e in MOVES:
        data = movetext.encode(e["before"] + raw(e) + e["after"], TABLE)
        assert e["addr"] == f"C0:{at + len(movetext.encode(e['before'], TABLE)):04X}"
        assert ROM[at:at + len(data)] == data
        assert "[" not in movetext.decode(data, TABLE)
        at += len(data)
    assert at == movetext.END


def test_script_without_english_builds_the_original_rom():
    texts = script.texts(MOVES, english=False)
    assert movetext.pack(texts, TABLE) == ROM[movetext.POINTERS:movetext.END]
    assert build.assemble(ROM, texts=texts) == ROM


def test_script_is_what_the_rom_holds():
    """moves.json was not edited by hand outside en and notes."""
    fresh = script.extract(ROM)
    assert [{k: v for k, v in e.items() if k != "notes"} | {"en": ""} for e in MOVES] == fresh


def test_dump_keeps_english_and_english_reaches_the_page():
    fresh = script.extract(ROM)
    old = [dict(e) for e in fresh]
    old[1] |= {"en": "ATOMIC FIRE", "notes": "x"}
    merged = script.merge(fresh, old)
    assert merged == old
    page = movetext.encode(script.texts(merged)[0], TABLE)
    assert movetext.encode("ATOMIC<sp>FIRE", TABLE) in page
    assert movetext.encode("放射火炎", TABLE) not in page


def test_no_copy_of_the_text_elsewhere():
    """No line of the move list occurs a second time, raw or inside a packed resource."""
    rest = [ROM[:movetext.POINTERS], ROM[movetext.END:]]
    for start, end in resources.extents(ROM):
        rest += [data for kind, data in resources.unpack(ROM, start, end) if kind == "lz"]
    needles = [movetext.encode(raw(e), TABLE) for e in MOVES]
    found = [(e["jp"], i) for e, n in zip(MOVES, needles) if len(n) >= 4 for i, data in enumerate(rest) if n in data]
    assert not found


def test_pictures_list_every_surveyed_text():
    """Each Japanese name in the survey table has a row under its resource; 7 is the move list font."""
    table = SURVEY.split("## Japanese to redraw")[1].split("## Already English")[0]
    surveyed, squeeze = {}, lambda text: re.sub(r"\s", "", text)
    for a, b, text in re.findall(r"^\| (\d+)(?:-(\d+))? \| (.*?) \|", table, re.M):
        for res in range(int(a), int(b or a) + 1):
            surveyed[res] = squeeze(text)
    del surveyed[7]
    assert {e["res"] for e in PICTURES} == set(surveyed)
    for e in PICTURES:
        if not 47 <= e["res"] <= 54 and e["res"] != 56:  # the survey only says "roles and names" / "the same" there
            assert squeeze(e["jp"]) in surveyed[e["res"]], e["id"]
    stages = [squeeze(e["jp"]) for e in PICTURES if e["res"] == 19]
    assert surveyed[19] == ",".join(stages)


def test_ids_are_unique():
    ids = [e["id"] for e in MOVES + PICTURES]
    assert len(ids) == len(set(ids))
