"""Build the English ROM: build/gojira_en.sfc from rom/Gojira - Kaijuu Daikessen (Japan).sfc.

    python -X utf8 build.py

Checks the dump against rom.sha1 first. Then it writes every resource back, with new pointers and a new checksum. The English
in script/pictures.json is drawn into its pictures (tools/draw.py), which are packed again; that in script/moves.json is drawn
into bank $E8 (tools/movefont.py), and the ROM grows to 4 MB. Without any English the output is the unmodified game.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402
import draw  # noqa: E402
import lz  # noqa: E402
import movefont  # noqa: E402
import movetext  # noqa: E402
import resources  # noqa: E402
import script  # noqa: E402

SRC = ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc"
OUT = ROOT / "build" / "gojira_en.sfc"
# Banks $E8-$FF are new space, used only when something no longer fits: $E8-$E9 for the move list, then the resources.
EXPANSION, FULL = 0x280000 + movefont.RESERVED, 0x400000
HEADER = 0xFFB0
MOVE_FONT = 7  # resource


def checksum(rom):
    """2.5 MB = 2 MB + 0.5 MB counted four times; 4 MB is a plain sum."""
    total = sum(rom) if len(rom) == FULL else sum(rom[:0x200000]) + 4 * sum(rom[0x200000:])
    return total & 0xFFFF


def fix_checksum(rom):
    rom[HEADER + 0x2C:HEADER + 0x30] = b"\xff\xff\x00\x00"
    total = checksum(rom)
    rom[HEADER + 0x2C:HEADER + 0x30] = (total ^ 0xFFFF).to_bytes(2, "little") + total.to_bytes(2, "little")


def assemble(src, texts=None, edits=None, repack=True):
    """The ROM with every known block written from its unpacked form. repack=False copies the resources without edits
    instead of packing them again: seconds, not a minute, and the same bytes (tests/test_identity.py).

    texts: the 8 move list pages as text; edits: {resource id: parts} (tools/resources.py). A resource that outgrew its
    place moves to the expansion, all others stay where the game has them.
    """
    edits = edits or {}
    rom = bytearray(src)
    codes = movetext.load_table()
    if texts is None:
        texts = [movetext.decode(data, codes) for _, _, data in movetext.pages(src)]
    text = movetext.pack(texts, codes)
    if movetext.POINTERS + len(text) > movetext.END:
        raise ValueError(f"move list is {movetext.POINTERS + len(text) - movetext.END} bytes too long")

    # Blank first: a byte nothing writes back shows up as a difference instead of passing by accident.
    slots = resources.extents(src)
    rom[movetext.POINTERS:movetext.END] = b"\xff" * (movetext.END - movetext.POINTERS)
    rom[lz.TABLE:] = b"\xff" * (len(rom) - lz.TABLE)

    rom[movetext.POINTERS:movetext.POINTERS + len(text)] = text
    rom[lz.TABLE:lz.TABLE + 3] = bytes((0x61, len(slots), 0))
    free = EXPANSION
    for i, (start, end) in enumerate(slots):
        if i in edits:
            blob = resources.pack(edits[i])
        else:
            blob = resources.pack(resources.unpack(src, start, end)) if repack else src[start:end]
        if len(blob) > end - start:
            start, free = free, free + len(blob)
            if free > FULL:
                raise ValueError(f"no room left in the expansion for resource {i}")
            if len(rom) < FULL:
                rom += b"\xff" * (FULL - len(rom))
        rom[start:start + len(blob)] = blob
        entry = lz.TABLE + 3 + 3 * i
        rom[entry:entry + 3] = (0xC00000 | start).to_bytes(3, "little")

    fix_checksum(rom)
    return bytes(rom)


def translate(src, moves, edits=None):
    """The ROM with the move list in English (entries of script/moves.json) and redrawn resources. A move without English
    stays Japanese; with no English at all the move list keeps the game's own code and place."""
    rom = assemble(src, edits=edits, repack=False)
    if any(e["en"] for e in moves):
        font = resources.unpack(src, *resources.extents(src)[MOVE_FONT])[1][1]
        rom = bytearray(movefont.install(rom.ljust(FULL, b"\xff"), moves, font))
        fix_checksum(rom)
    return bytes(rom)


def build(out=OUT):
    check_rom.check()
    src = SRC.read_bytes()
    rom = translate(src, script.load(script.MOVES), draw.edits(src, script.load(script.PICTURES)))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.read_bytes() != rom:  # the same ROM keeps its time: QA sheets are dated against it
        out.write_bytes(rom)
    strings = "".join(f"{i}\t{at:06X}\n" for i, at in movefont.addresses(rom, script.load(script.MOVES)))
    (out.parent / "strings.tsv").write_text(strings, encoding="utf-8", newline="\n")  # for the text coverage
    return out


if __name__ == "__main__":
    print("built", build().relative_to(ROOT).as_posix())
