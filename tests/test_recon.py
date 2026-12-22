"""The facts in docs/re/ hold for the original ROM: text coverage, resource table, compression, picture formats, survey."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import lz  # noqa: E402
import m7pic  # noqa: E402
import movetext  # noqa: E402

ROM = lz.ROM.read_bytes()
PTRS = lz.table(ROM)
SURVEY = (ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")
PICTURES = [*range(27, 39), *range(46, 57)]


def test_move_text_is_covered_and_roundtrips():
    table, at = movetext.load_table(), movetext.FIRST
    for _, pos, data in movetext.pages(ROM):
        assert pos == at
        text = movetext.decode(data, table)
        assert "[" not in text
        assert movetext.encode(text, table) == data
        at = pos + len(data)
    assert at == movetext.END


def test_resource_table():
    assert len(PTRS) == 193
    assert PTRS == sorted(PTRS)
    assert PTRS[0] == lz.TABLE + 3 + 3 * len(PTRS)  # the first resource starts right after the table


@pytest.mark.parametrize("i", [i for i, p in enumerate(PTRS) if ROM[p:p + 2] == b"\x0b\x00" and i != 192])
def test_container_streams_are_contiguous(i):
    p = PTRS[i]
    tiles, tmap, pal = (p + int.from_bytes(ROM[p + k:p + k + 2], "little") for k in (0, 2, 4))
    assert tiles == p + 11
    assert lz.decompress(ROM, tiles)[1] == tmap
    assert lz.decompress(ROM, tmap)[1] == pal
    lz.decompress(ROM, pal)


def test_pictures_roundtrip():
    quads = m7pic.tile_quads(lz.decompress(ROM, PTRS[39] + 3)[0])
    for i in PICTURES:
        data = lz.decompress(ROM, PTRS[i] + 3)[0]
        assert m7pic.encode(m7pic.decode(data, quads), quads) == data


def test_survey_lists_every_text_picture():
    rows = set()
    for a, b in re.findall(r"^\| (\d+)(?:-(\d+))? \|", SURVEY, re.M):
        rows |= set(range(int(a), int(b or a) + 1))
    assert {2, 7, 19, 163, *PICTURES, *range(67, 78)} - {38} <= rows
