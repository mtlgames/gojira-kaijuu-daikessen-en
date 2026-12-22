"""Unpack everything, pack it again: the ROM comes out byte for byte. An edit changes its own resource and nothing else."""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import lz  # noqa: E402
import m7pic  # noqa: E402
import movetext  # noqa: E402
import resources  # noqa: E402

ROM = build.SRC.read_bytes()
SLOTS = resources.extents(ROM)


def parts_of(rom, i):
    """Unpacks resource i of a built ROM; a moved one has no end in the table, so the original's part count cuts it."""
    start = lz.table(rom)[i]
    end = SLOTS[i][1] if start == SLOTS[i][0] else len(rom)
    return resources.unpack(rom, start, end)[:len(resources.unpack(ROM, *SLOTS[i]))]


def test_no_edits_gives_the_original_rom():
    rom = build.assemble(ROM)
    assert len(rom) == len(ROM)
    different = [f"{i:X}" for i in range(0, len(ROM), 256) if rom[i:i + 256] != ROM[i:i + 256]]
    assert not different


def test_most_of_the_table_is_really_unpacked():
    """The identity would also hold if everything were copied as raw bytes."""
    kinds = [[kind for kind, _ in resources.unpack(ROM, *slot)] for slot in SLOTS]
    assert sum(k.count("lz") for k in kinds) == 250
    for i in (2, 19):
        assert kinds[i][:4] == ["head", "lz", "lz", "lz"]
    for i in (7, *range(27, 40), *range(46, 57), *range(67, 78), 163):
        assert "lz" in kinds[i], i


def test_grown_resource_moves_and_the_rest_stays():
    quads = m7pic.tile_quads(resources.unpack(ROM, *SLOTS[39])[1][1])
    pic = resources.unpack(ROM, *SLOTS[27])
    noise = random.Random(1)  # doesn't compress, so both outgrow their place
    pic[1] = ("lz", m7pic.encode(m7pic.decode(noise.randbytes(len(pic[1][1])), quads), quads))
    logo = resources.unpack(ROM, *SLOTS[2])
    logo[1] = ("lz", noise.randbytes(len(logo[1][1])))
    rom = build.assemble(ROM, edits={27: pic, 2: logo})

    assert len(rom) == build.FULL
    assert parts_of(rom, 27) == pic
    assert parts_of(rom, 2) == logo
    old, new = lz.table(ROM), lz.table(rom)
    assert [i for i in range(len(old)) if old[i] != new[i]] == [2, 27]
    assert min(new[2], new[27]) == build.EXPANSION
    for i, (start, end) in enumerate(SLOTS):
        if i not in (2, 27):
            assert rom[start:end] == ROM[start:end]
    assert int.from_bytes(rom[0xFFDE:0xFFE0], "little") == sum(rom) & 0xFFFF


def test_shorter_move_page_shifts_the_pointers():
    codes = movetext.load_table()
    texts = [movetext.decode(data, codes) for _, _, data in movetext.pages(ROM)]
    texts[0] = texts[0].replace("<on><off>", "", 1)
    rom = build.assemble(ROM, texts=texts)
    assert [movetext.decode(data, codes) for _, _, data in movetext.pages(rom)] == texts
