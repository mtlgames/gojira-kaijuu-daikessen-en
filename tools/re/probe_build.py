"""Recon proof build (work/probe.sfc): shows that text and graphics can be changed and moved before any engine work.

    python -X utf8 tools/re/probe_build.py

- ROM expanded to 4 MB (banks $E8-$FF, filled with $FF)
- splash name 27 (Godzilla) replaced by picture 28 (Anguirus) turned upside down, stored in $E8:0000, pointer moved there
- staff page 47 replaced by page 56 the same way
- first Godzilla move name overwritten in place with MOVE cells from the second one
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import lz  # noqa: E402


def store(data):
    """Literal-only stream: valid for the game's decoder, no compression."""
    out = bytearray()
    for i in range(0, len(data) // 8 * 8, 8):
        out += b"\xff" + data[i:i + 8]
    rest = data[len(data) // 8 * 8:]
    return bytes(out + bytes([(1 << len(rest)) - 1]) + rest + b"\x00\x00\x00")


def main():
    rom = bytearray(lz.ROM.read_bytes())
    ptrs = lz.table(rom)
    rom += b"\xff" * (0x400000 - len(rom))
    at = 0x280000
    for target, source, flip in ((27, 28, True), (47, 56, False)):
        data, _ = lz.decompress(rom, ptrs[source] + 3)
        if flip:
            rows = [data[i:i + 128] for i in range(0, len(data), 128)]
            data = b"".join(reversed(rows))
        blob = bytes(rom[ptrs[target]:ptrs[target] + 3]) + store(data)
        assert lz.decompress(blob, 3)[0] == data
        rom[at:at + len(blob)] = blob
        entry = lz.TABLE + 3 + target * 3
        rom[entry:entry + 3] = (0xC00000 | at).to_bytes(3, "little")
        at += len(blob)
    text = 0x1244 + rom[0x1244:0x1300].index(b"\xd0\xd1\xd3\xd4")
    rom[text:text + 4] = b"\xd5\x23\x24\x25"
    out = ROOT / "work" / "probe.sfc"
    out.write_bytes(rom)
    print("wrote", out.relative_to(ROOT).as_posix(), f"{len(rom):X}")


if __name__ == "__main__":
    main()
