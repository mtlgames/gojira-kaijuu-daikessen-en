"""Every picture with Japanese in it turns into an image and back, and an edit changes only what was drawn."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import pictures  # noqa: E402
import script  # noqa: E402

GAME = pictures.Pictures(build.SRC.read_bytes())
WIDTH, HEIGHT = pictures.NAMES


def card(game, stage):
    """What the stage card draws for a stage (1-9): its sprites, on the ground colour of the names."""
    parts = game.parts(pictures.STAGES)
    ground = pictures.read_tile(parts[1][1][pictures.BLANK * 32:][:32])[0]
    img = pictures.Image.new("P", (256, 16), ground)
    for x, y, block, attributes in game.stage_lists()[stage - 1]:
        assert (y, attributes) == (0, 0)
        for part, at in ((0, (0, 0)), (1, (8, 0)), (16, (0, 8)), (17, (8, 8))):
            dots = pictures.read_tile(parts[1][1][(block + part) * 32:][:32])
            img.paste(pictures.Image.frombytes("P", (8, 8), dots), ((x ^ 0x80) + at[0], at[1]))
    return img  # the middle of the card is x = 128


def name(img, row):
    return img.crop((0, row * HEIGHT, WIDTH, (row + 1) * HEIGHT))


def test_the_list_is_the_survey():
    assert set(pictures.ALL) == {e["res"] for e in script.load(script.PICTURES)}


@pytest.mark.parametrize("res", pictures.ALL)
def test_unchanged_picture_gives_the_same_resource(res):
    assert all(parts == GAME.parts(r) for r, parts in GAME.store(res, GAME.load(res)).items())


def test_drawn_pictures_read_back():
    drawn, edits = {}, {}
    for res in pictures.ALL:
        img = drawn[res] = GAME.load(res)
        if res == pictures.STAGES:  # three names, each cut differently now
            for row in (1, 4, 9):
                img.paste(name(img, row).transpose(pictures.Image.Transpose.FLIP_LEFT_RIGHT), (0, row * HEIGHT))
        else:
            img.paste(img.transpose(pictures.Image.Transpose.ROTATE_180))  # as many different tiles as before
        edits |= GAME.store(res, img)
    built = pictures.Pictures(build.assemble(GAME.rom, edits=edits, repack=False))
    assert [res for res in pictures.ALL if built.load(res).tobytes() != drawn[res].tobytes()] == []


def test_stage_lists_pack_back():
    assert GAME._pack_lists(GAME.stage_lists()) == GAME.parts(pictures.STAGE_LISTS)[0][1]


def test_stage_card_shows_the_same_name_as_the_setup_screen():
    img = GAME.load(pictures.STAGES)
    img.paste(name(img, 3), (0, 9 * HEIGHT))
    built = pictures.Pictures(build.assemble(GAME.rom, edits=GAME.store(pictures.STAGES, img), repack=False))
    for game in (GAME, built):
        for stage in range(1, 10):
            if stage != 7:  # the original draws みなとみらい 21 five dots further left, as it is wider than the rest
                x = 128 - pictures.CARD_X
                assert card(game, stage).crop((x, 0, x + WIDTH, 16)).tobytes() == name(game.load(19), stage).tobytes(), stage
    assert card(built, 9).tobytes() == card(built, 3).tobytes()


def test_what_does_not_fit_is_refused():
    noise = pictures.Image.effect_noise((256, 256), 90).convert("L").point(lambda v: v & 15)
    noise = pictures.Image.frombytes("P", noise.size, noise.tobytes())
    title = GAME.load(2)
    title.paste(noise)
    with pytest.raises(ValueError, match="free"):
        GAME.store(2, title)
    stages = GAME.load(pictures.STAGES)
    stages.paste(noise.crop((0, 0, WIDTH, 160)))
    with pytest.raises(ValueError, match="51 different"):
        GAME.store(pictures.STAGES, stages)
    splash = GAME.load(27)
    splash.putpixel((0, 0), 4)
    with pytest.raises(ValueError, match="colour"):
        GAME.store(27, splash)
