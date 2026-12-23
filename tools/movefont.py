"""The move list in English: draws each move name in fonts/moves.txt and puts text, letters and code into the ROM.

    python -X utf8 tools/movefont.py ["Some text" ..]     print the width of each text, or check every line of script/moves.json

The game types a page cell by cell (16 dots) from a font in VRAM. Each line gets its own 32 font cells holding its letters
as drawn here, so letters may have any width; asm/moves.asm loads them. A line without English is drawn from the original font.
A name may take two lines ("\\n" in `en`) where the page has at most LINES lines in all.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import movetext

ROOT = movetext.ROOT
FONT, ASM = ROOT / "fonts" / "moves.txt", ROOT / "asm" / "moves.asm"
ASAR = ROOT / "tools" / "asar" / ("asar.exe" if sys.platform == "win32" else "asar")
CELL = 16  # dots, both ways
CELLS = 13  # of the 14 to the screen edge: the last is for the cursor; MECHAGODZILLA fills 13 too
MAX = CELLS * CELL
LINES = 5  # move names on one page (rows 10-19)
TOP = 3  # row of the cell where capitals start
SPACE = 6
FIRST_CELL = 0x20  # font cells $20-$BF, 32 for each line
SLOT, PAGE = 0x800, 0x4000  # bytes of letters for a line; from one page to the next
TILES, TEXT = 0xE80000, 0xE82800  # letters; pointer table and pages, in the gap behind page 0's five lines
RESERVED = 8 * PAGE  # bytes of the expansion taken, from bank $E8 on


def load_font(path=FONT):
    """{character: its dots, one string a row}"""
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if not ln.startswith("; ")]
    font = {}
    for block in "\n".join(lines).strip("\n").split("\n\n"):
        chars, *rows = [ln.split() for ln in block.splitlines()]
        for char, glyph in zip(chars, zip(*rows, strict=True), strict=True):
            if len({len(row) for row in glyph}) != 1 or set("".join(glyph)) - set(".#") or char in font:
                raise ValueError(f"glyph {char!r} in {path.name} is ragged or there twice")
            font[char] = glyph
    return font


def width(text, font, gap):
    return sum(SPACE if c == " " else len(font[c][0]) + gap for c in text) - (gap if text[-1:] != " " else 0)


def gap(text, font):
    """Two dots between letters; one where the line only fits that way."""
    return 2 if width(text, font, 2) <= MAX else 1


def draw(text, font):
    """16 rows of booleans, a whole number of cells wide."""
    between = gap(text, font)
    dots = width(text, font, between)
    if dots > MAX:
        raise ValueError(f"{text!r} is {dots} dots wide, the box holds {MAX}")
    rows, x = [[False] * (-(-dots // CELL) * CELL) for _ in range(CELL)], 0
    for char in text:
        if char == " ":
            x += SPACE
            continue
        for y, line in enumerate(font[char]):
            for i, dot in enumerate(line):
                if dot == "#":
                    rows[TOP + y][x + i] = True
        x += len(font[char][0]) + between
    return rows


def tiles(rows, column):
    """The upper and the lower half of a cell, 2 tiles each: white (colour 2) on black (1), 4 bits a dot."""
    out = []
    for top in (0, 8):
        half = b""
        for left in (0, 8):
            for row in rows[top:top + 8]:
                bits = sum(dot << 7 - i for i, dot in enumerate(row[column * CELL + left:][:8]))
                half += bytes((bits ^ 0xFF, bits))
            half += bytes(16)
        out.append(half)
    return out


def code(line, column):
    """Font cell of a column; as in the original, the lower half is 8 cells further on."""
    return FIRST_CELL + line * 0x20 + column // 8 * 0x10 + column % 8


def lines_of(entry, font, table, old_font):
    """A name as lines of (upper half, lower half) cells."""
    if entry["en"]:
        for text in entry["en"].split("\n"):
            rows = draw(text, font)
            yield [tiles(rows, c) for c in range(len(rows[0]) // CELL)]
    else:
        glyphs = movetext.encode((entry.get("raw") or entry["jp"]).replace(" ", "<sp>"), table)
        yield [[old_font[(b + half) * 64:][:64] for half in (0, 8)] for b in glyphs]


def layout(entries, old_font):
    """(letters for all pages, the pages as text for movetext.encode)"""
    font, table = load_font(), movetext.load_table()
    letters, texts = bytearray(b"\xff" * RESERVED), []
    for page, ptr in enumerate(sorted({e["ptr"] for e in entries})):
        text, line = "", 0
        for e in (e for e in entries if e["ptr"] == ptr):
            if e["box"] == "move_title":
                text += e["before"] + (e["en"] or e["jp"]).replace(" ", "<sp>") + e["after"]
                continue
            drawn = []
            for cells in lines_of(e, font, table, old_font):
                if line == LINES:
                    raise ValueError(f"{e['id']}: page {page} has more than {LINES} lines")
                at = page * PAGE + line * SLOT
                letters[at:at + SLOT] = bytes(SLOT)
                for column, halves in enumerate(cells):
                    for half, data in zip((0, 8), halves):
                        cell = at + (code(line, column) + half - code(line, 0)) * 64
                        letters[cell:cell + 64] = data
                drawn.append("".join(f"[{code(line, c):02X}]" for c in range(len(cells))))
                line += 1
            text += e["before"] + "<namebr><br>".join(drawn) + e["after"]
        texts.append(text)
    return letters, texts


def install(rom, entries, old_font):
    """The ROM (already 4 MB) with the drawn move list. Checksum: up to the caller."""
    rom = bytearray(rom)
    letters, texts = layout(entries, old_font)
    table = movetext.load_table()
    text = movetext.pack(texts, table, base=TEXT & 0xFFFF)
    if TEXT + len(text) > TILES + PAGE:
        raise ValueError("the move list text runs into the letters of page 1")
    at = TILES & 0x3FFFFF
    rom[at:at + RESERVED] = letters
    at = TEXT & 0x3FFFFF
    rom[at:at + len(text)] = text
    rom[movetext.POINTERS:movetext.END] = b"\xff" * (movetext.END - movetext.POINTERS)
    return patch(rom)


def addresses(rom, entries):
    """(id, address of its first byte) for each text of the installed move list: what tools/tour.py counts as shown."""
    table = movetext.load_table()
    for page, ptr in enumerate(sorted({e["ptr"] for e in entries})):
        at = TEXT + 2 * page & 0x3FFFFF
        start = TEXT & 0xFF0000 | int.from_bytes(rom[at:at + 2], "little")
        data, line = rom[start & 0x3FFFFF:][:0x800], 0
        for e in (e for e in entries if e["ptr"] == ptr):
            if e["box"] == "move_title":
                yield e["id"], start + len(movetext.encode(e["before"], table))
            else:
                yield e["id"], start + data.index(code(line, 0))  # each drawn line has its own font cells
                line += e["en"].count("\n") + 1


def patch(rom):
    """The ROM with asm/moves.asm applied."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "rom.sfc"
        out.write_bytes(rom)
        run = subprocess.run([str(ASAR), "--fix-checksum=off", f"-DTEXT=${TEXT:06X}", f"-DTILES=${TILES:06X}", str(ASM), str(out)],
                             capture_output=True, text=True, errors="replace")
        if run.returncode or run.stderr.strip():
            raise ValueError(f"asar: {run.stdout}{run.stderr}")
        return out.read_bytes()


def main():
    import script
    font = load_font()
    todo = [("", t) for t in sys.argv[1:]] or [(e["id"], line) for e in script.load(script.MOVES) if e["box"] == "move_name"
                                               for line in e["en"].split("\n") if line]
    wide = 0
    for name, text in todo:
        dots = width(text, font, gap(text, font))
        wide += dots > MAX
        print(f"{name}\t{dots}\t{'TOO WIDE' if dots > MAX else 'tight' if gap(text, font) == 1 else ''}\t{text}")
    print(f"{len(todo)} lines, {wide} wider than {MAX} dots")
    return 1 if wide else 0


if __name__ == "__main__":
    sys.exit(main())
