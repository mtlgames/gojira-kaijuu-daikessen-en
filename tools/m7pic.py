"""The quadrant pictures: VS splash names (resources 27-38) and staff roll pages (46-56).

    python -X utf8 tools/m7pic.py render work/res OUTDIR     one PNG per picture (4 greys: colour index 0-3)

They are Mode 7 tilemap rows, 128 bytes wide. Resource 39 holds the 256 tiles they use: every byte is 2x2 fat pixels
(4x4 dots each) of 2 bits, so a picture is 256 fat pixels wide.
"""
import sys
from pathlib import Path

from PIL import Image

GREYS = (0, 85, 170, 255)


def tile_quads(res39):
    """For each tile number: colour of (top left, top right, bottom left, bottom right)."""
    out = []
    for t in range(256):
        tile = res39[t * 64:t * 64 + 64]
        quad = (tile[0], tile[4], tile[32], tile[36])
        for i, v in enumerate(tile):
            assert v == quad[(i // 32) * 2 + (i % 8) // 4], "tile is not made of quadrants"
        out.append(quad)
    assert len(set(out)) == 256
    return out


def decode(data, quads):
    rows = len(data) // 128
    img = Image.new("P", (256, rows * 2))
    img.putpalette([g for v in GREYS for g in (v, v, v)] + [0] * (768 - 12))
    px = img.load()
    for i, b in enumerate(data):
        x, y = i % 128 * 2, i // 128 * 2
        q = quads[b]
        px[x, y], px[x + 1, y], px[x, y + 1], px[x + 1, y + 1] = q
    return img


def encode(img, quads):
    index = {q: t for t, q in enumerate(quads)}
    px = img.load()
    return bytes(index[px[x, y], px[x + 1, y], px[x, y + 1], px[x + 1, y + 1]]
                 for y in range(0, img.height, 2) for x in range(0, 256, 2))


def main():
    res, out = Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    quads = tile_quads((res / "039_0.bin").read_bytes())
    for i in [*range(27, 39), *range(46, 57)]:
        data = (res / f"{i:03d}_0.bin").read_bytes()
        img = decode(data, quads)
        assert encode(img, quads) == data
        img.convert("L").save(out / f"{i:03d}.png")
    print("ok: every picture encodes back to its own bytes")


if __name__ == "__main__":
    main()
