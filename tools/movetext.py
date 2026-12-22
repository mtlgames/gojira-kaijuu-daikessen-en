"""The only string text in the game: the move list typed out on the player monster select screen.

    python -X utf8 tools/movetext.py        print the 8 pages

Eight 16-bit pointers at $C0:1234 (one per monster, in cursor order) to strings in bank $C0, read by $C0:0DC6.
A byte is a font cell of resource 7: tilemap word = code * 2, and code + 8 is the lower half of a move name's glyph.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc"
TBL = ROOT / "tbl" / "jp.tbl"
POINTERS, FIRST, END = 0x1234, 0x1244, 0x1633


def load_table():
    out = {}
    for line in TBL.read_text(encoding="utf-8").splitlines():
        if line and line[0] != "#":
            code, _, char = line.partition("=")
            out[int(code, 16)] = char
    return out


def pages(rom):
    """(monster, offset, bytes including the 00) for each page."""
    for i in range(8):
        at = int.from_bytes(rom[POINTERS + i * 2:POINTERS + i * 2 + 2], "little")
        yield i, at, rom[at:rom.index(0, at) + 1]


def decode(data, table):
    return "".join(table.get(b, f"[{b:02X}]") for b in data)


def encode(text, table):
    back = {v: k for k, v in table.items()}
    out = bytearray()
    for token in re.findall(r"\[[0-9A-F]{2}\]|<\w+>|.", text):
        out.append(int(token[1:3], 16) if token[0] == "[" else back[token])
    return bytes(out)


def pack(texts, table, base=POINTERS):
    """The pointer table and the 8 pages behind it, as the bytes from `base` (address in its bank) on."""
    pointers, body = bytearray(), bytearray()
    for text in texts:
        pointers += (base + 16 + len(body)).to_bytes(2, "little")
        body += encode(text, table)
    return bytes(pointers + body)


def main():
    rom, table = ROM.read_bytes(), load_table()
    at = FIRST
    for i, pos, data in pages(rom):
        assert pos == at, f"gap before page {i}: {at:X} != {pos:X}"
        at = pos + len(data)
        text = decode(data, table)
        assert encode(text, table) == data
        print(i, f"{pos:X}", len(data), text.replace("<on>", "").replace("<off>", ""))
    print(f"text ends at {at:X}")
    assert at == END


if __name__ == "__main__":
    main()
