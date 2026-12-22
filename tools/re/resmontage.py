"""Contact sheets of every unpacked tile resource (work/res, from tools/lz.py dump), 4bpp with its own palette.

    python -X utf8 tools/re/resmontage.py work/res work/resm [--cols 16] [--ids 40,65,112] [--rom HEX LEN NAME ..]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]


def palette(data):
    out = []
    for i in range(0, len(data) - 1, 2):
        w = data[i] | data[i + 1] << 8
        out.append(((w & 31) * 255 // 31, (w >> 5 & 31) * 255 // 31, (w >> 10 & 31) * 255 // 31))
    return out


GREY = [(i * 17,) * 3 for i in range(16)]


def render(data, pal, cols=16):
    n = len(data) // 32
    rows = max(1, -(-n // cols))
    img = Image.new("RGB", (cols * 8, rows * 8), (60, 0, 60))
    px = img.load()
    for t in range(n):
        o, tx, ty = t * 32, t % cols * 8, t // cols * 8
        for y in range(8):
            a, b, c, d = data[o + y * 2], data[o + y * 2 + 1], data[o + 16 + y * 2], data[o + 17 + y * 2]
            for x in range(8):
                s = 7 - x
                v = (a >> s & 1) | (b >> s & 1) << 1 | (c >> s & 1) << 2 | (d >> s & 1) << 3
                px[tx + x, ty + y] = pal[v]
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("res")
    ap.add_argument("out")
    ap.add_argument("--cols", type=int, default=16)
    ap.add_argument("--ids", default="")
    ap.add_argument("--zoom", type=int, default=1)
    ap.add_argument("--grey", action="store_true")
    a = ap.parse_args()
    ids = {int(x) for x in a.ids.split(",") if x}
    items = []
    for f in sorted(Path(a.res).glob("*_0.bin")):
        i = int(f.name[:3])
        if ids and i not in ids:
            continue
        data = f.read_bytes()
        if len(data) < 0x100:
            continue
        pf = f.with_name(f"{i:03d}_1.bin")
        pal = palette(pf.read_bytes())[:16] if pf.exists() and not a.grey else GREY
        pal = (pal + GREY)[:16]
        img = render(data, pal, a.cols)
        if a.zoom > 1:
            img = img.resize((img.width * a.zoom, img.height * a.zoom), 0)
        items.append((i, len(data), img))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    W, H = 1100, 1100
    page, x, y, colw, n = Image.new("RGB", (W, H), (30, 30, 30)), 0, 0, 0, 1
    draw = ImageDraw.Draw(page)
    for i, size, img in items:
        for top in range(0, img.height, H - 14):  # a tall block runs over several columns
            part = img.crop((0, top, img.width, min(img.height, top + H - 14)))
            if y + part.height + 14 > H:
                x, y, colw = x + colw + 6, 0, 0
            if x + part.width > W:
                page.save(out / f"p{n}.png")
                n, page, x, y, colw = n + 1, Image.new("RGB", (W, H), (30, 30, 30)), 0, 0, 0
                draw = ImageDraw.Draw(page)
            draw.text((x, y), f"{i} {size:X}+{top // 8 // a.zoom * a.cols * 32:X}", fill=(255, 255, 0))
            page.paste(part, (x, y + 12))
            y, colw = y + part.height + 14, max(colw, part.width)
    page.save(out / f"p{n}.png")
    print(len(items), "blocks on", n, "pages")


if __name__ == "__main__":
    main()
