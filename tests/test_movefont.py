"""The English move list: what the game will type is what the font draws, and nothing else in the ROM changes."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import markers  # noqa: E402
import movefont  # noqa: E402
import movetext  # noqa: E402
import script  # noqa: E402

SRC = build.SRC.read_bytes()
MOVES = script.load(script.MOVES)
FONT = movefont.load_font()
# Reader operands, the jump to the loader, the old text with the loader in it, the checksum, the expansion.
ALLOWED = [(0x0DCD, 0x0DD1), (0x10B3, 0x10B8), (0x10BF, 0x10C7), (0x10F8, 0x10FC), (0x112F, 0x1133), (0x114B, 0x1151),
           (0x1156, 0x115A), (movetext.POINTERS, movetext.END), (0xFFDC, 0xFFE0), (0x280000, build.FULL)]


def screen(rom, page):
    """The lines of a page as the game puts them together: 16 rows of dots each."""
    at = movefont.TEXT & 0x3FFFFF
    start = int.from_bytes(rom[at + page * 2:at + page * 2 + 2], "little") | 0x280000
    letters = (movefont.TILES & 0x3FFFFF) + page * movefont.PAGE
    out = []
    body = rom[start:rom.index(0, start)].split(b"\xfc")[1:-1]
    for line in body:
        rows = [[] for _ in range(16)]
        for cell in (b for b in line if b < 0xF0):
            for half in (0, 8):
                tiles = letters + (cell + half - movefont.FIRST_CELL) * 64
                for y in range(8):
                    for left in (0, 32):
                        low, white = rom[tiles + left + y * 2], rom[tiles + left + y * 2 + 1]
                        assert low ^ white == 0xFF
                        rows[half + y] += [bool(white >> 7 - x & 1) for x in range(8)]
        out.append(rows)
    return out


def test_pages_show_what_the_font_draws():
    entries = markers.moves_markers(MOVES)
    rom = build.translate(SRC, entries)
    assert len(rom) == build.FULL
    for page in range(8):
        names = [e["en"] for e in entries if e["id"].startswith(f"move_{page}_") and e["box"] == "move_name"]
        assert screen(rom, page) == [movefont.draw(name, FONT) for name in names]
    spots = [i for i in range(len(SRC)) if rom[i] != SRC[i]]
    assert spots and all(any(a <= i < b for a, b in ALLOWED) for i in spots)
    assert int.from_bytes(rom[0xFFDE:0xFFE0], "little") == sum(rom) & 0xFFFF


def test_two_line_name_and_untranslated_lines():
    entries = [e | {"en": "High-Temperature\nGeothermal Napalm" if e["id"] == "move_4_4" else ""} for e in MOVES]
    page = screen(build.translate(SRC, entries), 4)
    assert len(page) == 5
    assert page[3:] == [movefont.draw("High-Temperature", FONT), movefont.draw("Geothermal Napalm", FONT)]
    assert len(page[0][0]) == 6 * movefont.CELL  # 地熱ナパーム in the original glyphs


def test_no_english_is_the_original_rom():
    assert build.translate(SRC, [e | {"en": ""} for e in MOVES]) == SRC


def test_the_script_fits_and_every_text_has_its_address():
    rom, table = build.translate(SRC, MOVES), movetext.load_table()
    at = dict(movefont.addresses(rom, MOVES))
    assert list(at) == [e["id"] for e in MOVES] and list(at.values()) == sorted(set(at.values()))
    for e in MOVES:
        if e["box"] == "move_title":
            assert table[rom[at[e["id"]] & 0x3FFFFF]] == e["jp"][0]
        else:
            assert rom[(at[e["id"]] & 0x3FFFFF) - 1] == movetext.encode(e["before"], table)[-1]


def test_limits():
    assert {chr(c) for c in range(0x21, 0x7F)} == set(FONT)
    with pytest.raises(ValueError, match="dots wide"):
        movefont.draw("W" * 30, FONT)
    with pytest.raises(ValueError, match="more than 5 lines"):
        build.translate(SRC, [e | {"en": "a\nb"} for e in MOVES if e["ptr"] == "C0:123E"])
