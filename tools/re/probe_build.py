"""Proof build (work/probe.sfc): the build's edits work in the game, before there is any English.

    python -X utf8 tools/re/probe_build.py

- splash name 27 (Godzilla) replaced by picture 28 (Anguirus) turned upside down: packed again, fits in place or moves
- staff page 47 replaced by page 56, with an incompressible bottom strip so that it must move to bank $EA (4 MB ROM)
- first Godzilla move name changed to other cells, one blink pair shorter, so every later page moves
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[1:1] = [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import lz  # noqa: E402
import movetext  # noqa: E402
import resources  # noqa: E402


def main():
    src = lz.ROM.read_bytes()
    slots = resources.extents(src)
    edits = {}
    for target, source in ((27, 28), (47, 56)):
        head, (_, data), *rest = resources.unpack(src, *slots[source])
        if target == 27:
            data = b"".join(reversed([data[i:i + 128] for i in range(0, len(data), 128)]))
        else:
            data = data[:-128 * 16] + random.Random(1).randbytes(128 * 16)
        edits[target] = [head, ("lz", data), *rest]
    codes = movetext.load_table()
    texts = [movetext.decode(data, codes) for _, _, data in movetext.pages(src)]
    old = movetext.decode(b"\xd0\xd1\xd3\xd4", codes)
    assert old in texts[0]
    texts[0] = texts[0].replace(old, movetext.decode(b"\xd5\x23\x24\x25", codes), 1).replace("<on><off>", "", 1)
    rom = build.assemble(src, texts, edits)
    for i, at in enumerate(lz.table(rom)):
        if at != slots[i][0]:
            print(f"resource {i} moved to {at:X}")
    out = ROOT / "work" / "probe.sfc"
    out.write_bytes(rom)
    print("wrote", out.relative_to(ROOT).as_posix(), f"{len(rom):X}")


if __name__ == "__main__":
    main()
