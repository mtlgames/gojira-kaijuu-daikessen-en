"""The English ROM differs from the original only where the build means to write, and nothing still uses what it replaced."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]

import build  # noqa: E402
import draw  # noqa: E402
import lz  # noqa: E402
import movefont  # noqa: E402
import movetext  # noqa: E402
import resources  # noqa: E402
import romdiff  # noqa: E402
import script  # noqa: E402

SRC = build.SRC.read_bytes()
SLOTS = resources.extents(SRC)
EDITS = draw.edits(SRC, script.load(script.PICTURES))
MOVES = script.load(script.MOVES)
ROM = build.translate(SRC, MOVES, EDITS)
CODE = 0x20000  # banks $C0 and $C1


def spans(offsets):
    """Sorted offsets as (start, end) runs."""
    out = []
    for i in offsets:
        if out and out[-1][1] == i:
            out[-1][1] = i + 1
        else:
            out.append([i, i + 1])
    return out


def asm_spans():
    """What asm/moves.asm writes: every byte that comes out changed on an all-00 or an all-FF image (asar wants a header)."""
    touched = set()
    for fill in (b"\x00", b"\xff"):
        blank = fill * 0xFFB0 + SRC[0xFFB0:0x10000] + fill * (len(SRC) - 0x10000)
        image = movefont.patch(blank)
        assert len(image) == len(blank)
        touched |= {i for i, (new, old) in enumerate(zip(image, blank)) if new != old}
    return spans(sorted(touched))


ASM = asm_spans()
HOOKS = [(lo, hi) for lo, hi in ASM if not movetext.POINTERS <= lo < movetext.END]


def writes():
    """(offset, original bytes, new bytes, writer) of everything the build puts into the ROM."""
    def put(at, data, by):
        out.append((at, SRC[at:at + len(data)].ljust(len(data), b"\xff"), bytes(data), by))

    out, table = [], lz.table(ROM)
    for i, parts in EDITS.items():
        put(table[i], resources.pack(parts), f"resource {i}")
        put(lz.TABLE + 3 + 3 * i, (0xC00000 | table[i]).to_bytes(3, "little"), f"pointer {i}")
    font = resources.unpack(SRC, *SLOTS[build.MOVE_FONT])[1][1]
    letters, texts = movefont.layout(MOVES, font)
    text = movetext.pack(texts, movetext.load_table(), base=movefont.TEXT & 0xFFFF)
    at = movefont.TEXT - movefont.TILES
    letters[at:at + len(text)] = text
    put(movefont.TILES & 0x3FFFFF, letters, "move list")
    for lo, hi in ASM:
        put(lo, ROM[lo:hi], "asm/moves.asm")
    put(0xFFDC, ROM[0xFFDC:0xFFE0], "checksum")
    return out


def test_nothing_is_written_elsewhere():
    # Blanked by the build: the old move list, and the old place of each redrawn picture.
    blanked = [range(movetext.POINTERS, movetext.END)] + [range(*SLOTS[i]) for i in EDITS]
    errors, allowed = romdiff.check(SRC, ROM, blanked, writes())
    assert errors == []
    assert allowed


def test_a_stray_write_is_found():
    bad = bytearray(ROM)
    bad[0x8000] ^= 0xFF
    errors, _ = romdiff.check(SRC, bytes(bad), [range(movetext.POINTERS, movetext.END)] + [range(*SLOTS[i]) for i in EDITS], writes())
    assert errors and errors[0].startswith("0x008000")


def test_other_resources_keep_their_place():
    assert [i for i, (old, new) in enumerate(zip(lz.table(SRC), lz.table(ROM), strict=True)) if old != new and i not in EDITS] == []


def long_references(rom, lo, hi):
    """Offsets in the code of 24-bit addresses from lo to hi, in banks $C0 on or their mirror at $40."""
    return [i for i in range(CODE - 2) if not movetext.POINTERS <= i < movetext.END
            and any(lo | bank <= int.from_bytes(rom[i:i + 3], "little") < hi | bank for bank in (0x400000, 0xC00000))]


def test_no_reader_of_the_old_text_is_left():
    def readers(rom):
        """Behind an opcode with a long address: xF, JSL or JML."""
        return [i for i in long_references(rom, movetext.POINTERS - 1, movetext.END) if rom[i - 1] & 15 == 15 or rom[i - 1] in (0x22, 0x5C)]
    assert [f"{i:X}" for i in readers(SRC)] == ["DCE", "10C0", "10F9", "1130", "114C", "1157"]
    assert readers(ROM) == []
    assert SRC[0x10C4:0x10C7] == b"\xe9\x34\x12" != ROM[0x10C4:0x10C7]  # SBC #$1234: pointer to text position


def test_pictures_are_reached_only_through_the_table():
    moved = [i for i in EDITS if lz.table(ROM)[i] != SLOTS[i][0]]
    assert moved
    assert {i: refs for i in moved if (refs := long_references(SRC, SLOTS[i][0], SLOTS[i][0] + 1))} == {}


@pytest.mark.parametrize("lo,hi", HOOKS)
def test_no_jump_lands_inside_a_hook(lo, hi):
    """Any byte that could be a branch or jump counts, so this may need a look when it fails, but it can't miss one."""
    inside = range(lo + 1, hi)
    short = [i for i in range(lo - 130, hi + 128) if SRC[i] in (0x10, 0x30, 0x50, 0x70, 0x80, 0x90, 0xB0, 0xD0, 0xF0)
             and i + 2 + (SRC[i + 1] ^ 0x80) - 0x80 in inside]
    long = [i for i in range(0x10000 - 3) if SRC[i] in (0x4C, 0x20) and int.from_bytes(SRC[i + 1:i + 3], "little") in inside
            or SRC[i] == 0x82 and (i + 3 + int.from_bytes(SRC[i + 1:i + 3], "little")) & 0xFFFF in inside]
    far = [i for i in range(CODE - 4) if SRC[i] in (0x22, 0x5C) and int.from_bytes(SRC[i + 1:i + 4], "little") - 0xC00000 in inside]
    # Not jumps: SEP #$20, REP #$10 = E2 20 C2 10 reads as JSR $10C2; at F1BE a BRA has the 20.
    found = [i for i in short + long + far if SRC[i - 1:i + 3] != b"\xe2\x20\xc2\x10" and SRC[i - 1:i + 1] != b"\x80\x20"]
    assert [f"{i:X}" for i in found] == []
