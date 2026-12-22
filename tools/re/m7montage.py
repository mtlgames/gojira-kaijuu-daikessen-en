"""Contact sheet of resources as Mode 7 tiles (64 bytes, one byte per pixel), greyscale by value.

    python -X utf8 tools/re/m7montage.py work/res OUT.png --ids 27-39,46-56 [--cols 16] [--zoom 1]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def m7(data, cols):
    n = len(data) // 64
    img = Image.new("L", (cols * 8, -(-n // cols) * 8))
    top = max(max(data), 1)
    for t in range(n):
        tile = Image.frombytes("L", (8, 8), bytes(v * 255 // top for v in data[t * 64:t * 64 + 64]))
        img.paste(tile, (t % cols * 8, t // cols * 8))
    return img


def ids(s):
    for part in s.split(","):
        a, _, b = part.partition("-")
        yield from range(int(a), int(b or a) + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("res")
    ap.add_argument("out")
    ap.add_argument("--ids", required=True)
    ap.add_argument("--cols", type=int, default=16)
    ap.add_argument("--zoom", type=int, default=1)
    a = ap.parse_args()
    cells = []
    for i in ids(a.ids):
        data = (Path(a.res) / f"{i:03d}_0.bin").read_bytes()
        img = m7(data, a.cols)
        cells.append((i, len(data), max(data), img.resize((img.width * a.zoom, img.height * a.zoom), 0)))
    w = max(c[3].width for c in cells) + 6
    per = max(1, 1100 // w)
    rows, y = [cells[i:i + per] for i in range(0, len(cells), per)], 0
    page = Image.new("RGB", (per * w, sum(max(c[3].height for c in r) + 14 for r in rows)), (60, 0, 60))
    draw = ImageDraw.Draw(page)
    for r in rows:
        for k, (i, size, top, img) in enumerate(r):
            draw.text((k * w, y), f"{i} {size:X} max{top}", fill=(255, 255, 0))
            page.paste(img, (k * w, y + 12))
        y += max(c[3].height for c in r) + 14
    page.save(a.out)
    print(page.size)


if __name__ == "__main__":
    main()
