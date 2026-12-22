"""Every Japanese picture is redrawn in English, lands in the ROM as drawn, and text that doesn't fit is refused."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import draw  # noqa: E402
import pictures  # noqa: E402
import script  # noqa: E402

GAME = pictures.Pictures(build.SRC.read_bytes())
ENTRIES = script.load(script.PICTURES)
DRAWN = draw.draw_all(GAME, ENTRIES)


def changed(new, old):
    return {(i % old.width, i // old.width) for i, (a, b) in enumerate(zip(new.tobytes(), old.tobytes())) if a != b}


def test_every_picture_of_the_survey_is_redrawn():
    assert set(DRAWN) == set(pictures.ALL)
    assert [res for res, img in DRAWN.items() if not changed(img, GAME.load(res))] == []


def test_the_rom_shows_them_as_drawn():
    edits = {}
    for res, img in DRAWN.items():
        edits |= GAME.store(res, img)
    built = pictures.Pictures(build.assemble(GAME.rom, edits=edits, repack=False))
    assert [res for res, img in DRAWN.items() if built.load(res).tobytes() != img.tobytes()] == []


@pytest.mark.parametrize("res", draw.KEPT)
def test_logos_and_button_codes_stay(res):
    outside = {(x, y) for x, y in changed(DRAWN[res], GAME.load(res))
               if not any(left <= x < left + w and top <= y < top + h for left, top, w, h in draw.KEPT[res])}
    assert outside == set()


def test_only_the_stage_names_of_their_sheet_change():
    width, height = pictures.NAMES
    assert all(x < width and y < height * pictures.STAGE_ROWS for x, y in changed(DRAWN[19], GAME.load(19)))


def middle(img, box):
    """Centre of the ink in a box, by its outermost columns; the box's most common colour is the background."""
    part = img.crop(box)
    data, common = part.tobytes(), max(part.getcolors())[1]
    columns = {i % part.width for i, dot in enumerate(data) if dot != common}
    return box[0] + (min(columns) + max(columns) + 1) / 2


@pytest.mark.parametrize("res", [2, *range(27, 38), 46])  # title, VS splash names, title over the staff
def test_centred_lines_are_centred_on_the_screen(res):
    img = DRAWN[res]
    assert abs(middle(img, (0, 0, 256, 112 if res == 46 else img.height)) - 128) <= 2


@pytest.mark.parametrize("row", range(pictures.STAGE_ROWS))
def test_stage_names_are_centred_like_the_original(row):
    width, height = pictures.NAMES
    box = (0, row * height, width, (row + 1) * height)
    centres = [middle(GAME.load(19), (0, r * height, width, (r + 1) * height)) for r in range(pictures.STAGE_ROWS)]
    assert abs(middle(DRAWN[19], box) - sorted(centres)[len(centres) // 2]) <= 2


@pytest.mark.parametrize("res", [19, 47, 55, 77])  # stage names, staff pages, a plate
def test_text_that_does_not_fit_is_refused(res):
    entries = [e | {"en": "Fuji Fuji Fuji Fuji Fuji Fuji Fuji Fuji"} for e in ENTRIES if e["res"] == res]
    with pytest.raises(ValueError):
        draw.draw_all(GAME, entries)


def test_a_picture_half_translated_is_refused():
    with pytest.raises(ValueError, match="no English"):
        draw.draw_all(GAME, [ENTRIES[0], ENTRIES[1] | {"en": ""}])
