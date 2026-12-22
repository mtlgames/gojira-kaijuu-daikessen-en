"""Draw the container resources (tiles + tilemap + palette, tools/lz.py dump) as the screen shows them.

    python -X utf8 tools/re/contmontage.py work/res OUTDIR [--ids 0-3,14] [--tiles]   one PNG per resource

The tilemap's tile numbers are used as they are, minus the lowest non-blank tile when they run past the tile block.
--tiles draws the raw tile sheet instead (16 per row).
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

sys.path.append(str(Path(__file__).resolve().parent))
from resmontage import palette, render  # noqa: E402


def ids(s):
    for part in s.split(","):
        a, _, b = part.partition("-")
        yield from range(int(a), int(b or a) + 1)


def tile(data, n, pal, base=0):
    img = render(data[n * 32:n * 32 + 32].ljust(32, b"\0"), pal[base:base + 16], 1)
    return img


def draw(res, i, sheet):
    tiles = (res / f"{i:03d}_tiles.bin").read_bytes()
    pal = palette((res / f"{i:03d}_pal.bin").read_bytes())
    pal += [(x, x, x) for x in range(0, 256)]
    if sheet:
        return render(tiles, pal[:16])
    m = (res / f"{i:03d}_map.bin").read_bytes()
    words = [m[k] | m[k + 1] << 8 for k in range(0, len(m), 2)]
    screens = max(1, len(words) // 1024)
    wide = 2 if screens > 1 else 1
    img = Image.new("RGB", (256 * wide, 256 * -(-screens // wide)))
    pals = sorted({w >> 10 & 7 for w in words})
    cache = {}
    for k, w in enumerate(words):
        s, r, c = k // 1024, k % 1024 // 32, k % 32
        key = w & 0xFFFF
        if key not in cache:
            base = pals.index(w >> 10 & 7) * 16 if len(pals) * 16 <= len(pal) - 256 else 0
            t = tile(tiles, w & 0x3FF, pal, base)
            if w & 0x4000:
                t = t.transpose(Image.FLIP_LEFT_RIGHT)
            if w & 0x8000:
                t = t.transpose(Image.FLIP_TOP_BOTTOM)
            cache[key] = t
        img.paste(cache[key], (s % wide * 256 + c * 8, s // wide * 256 + r * 8))
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("res")
    ap.add_argument("out")
    ap.add_argument("--ids", default="0-3,14,19,24-26,42-45,113-114,143-151,182-192")
    ap.add_argument("--tiles", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for i in ids(a.ids):
        draw(Path(a.res), i, a.tiles).save(out / f"{i:03d}{'_t' if a.tiles else ''}.png")


if __name__ == "__main__":
    main()
