"""Marker build: every text in script/ replaced by its id and filled to the size of its box, to measure the boxes in-game.

    python -X utf8 tools/markers.py              writes work/markers.sfc
    python -X utf8 tools/markers.py --torture    writes work/torture.sfc: every letter of fonts/moves.txt on Mechagodzilla's page
    python -X utf8 tools/debug/regen.py "moves_*" "splash_*" .. --rom work/markers.sfc --out work/markers

Whatever still shows Japanese in the marker build is text nobody extracted. The boxes and their proof shots: docs/boxes.tsv.
"""
import string
import sys
from collections import Counter

import movefont
import movetext
import pictures
import script

sys.path.append(str(movetext.ROOT))
import build  # noqa: E402

TINY = movefont.load_font(movetext.ROOT / "fonts" / "tiny.txt")
FILL = "The quick brown fox jumps over the lazy dog. "


def moves_markers(entries):
    font, out = movefont.load_font(), []
    for e in entries:
        if e["box"] == "move_title":  # capitals and spaces only
            en = "PAGE " + string.ascii_uppercase[int(e["id"].split("_")[1])] + " WWWWWW"
        else:
            en = f"[{e['id']}] "
            for char in FILL:
                if movefont.width(en + char, font, 2) > movefont.MAX:
                    break
                en += char
        out.append(e | {"en": en})
    return out


def torture(entries):
    """All printable characters and a double space, over the five lines of page 5."""
    chars = [c for c in map(chr, range(0x21, 0x7F))]
    step = -(-len(chars) // movefont.LINES)
    lines = ["".join(chars[i:i + step]) for i in range(0, len(chars), step)]
    lines[-1] += "  A"
    page = {f"move_5_{n + 1}": line for n, line in enumerate(lines)}
    return [e | {"en": page.get(e["id"], "")} for e in entries]


def write(img, x, y, text, colour, scale=1, advance=None):
    """Capitals from fonts/tiny.txt, cut at the edge of the picture."""
    for char in text.upper():
        glyph = TINY.get(char, ("..",) * 5)  # a space
        for row, line in enumerate(glyph):
            for col, dot in enumerate(line):
                box = (x + col * scale, y + row * scale, x + (col + 1) * scale, y + (row + 1) * scale)
                if dot == "#" and box[2] <= img.width and box[3] <= img.height:
                    img.paste(colour, box)
        x += advance or (len(glyph[0]) + 1) * scale


def ruler(label, length):
    """`label`, then the last digit of each letter's position up to `length`."""
    return label + "".join(str(i % 10) for i in range(len(label), length))


def frame(img, colour):
    w, h = img.size
    for box in ((0, 0, w, 2), (0, h - 2, w, h), (0, 0, 2, h), (w - 2, 0, w, h)):
        img.paste(colour, box)


def picture_marker(res, img, ids):
    labels = [f"[{i}]" for i in ids]
    kind = pictures.kind(res)
    if res == 19:
        for label in labels:
            y = int(label.strip("[]").split("_")[1]) * pictures.NAMES[1] - pictures.NAMES[1]
            img.paste(0, (0, y, pictures.NAMES[0], y + pictures.NAMES[1]))
            write(img, 1, y + 3, ruler(label, pictures.NAMES[0] // 8), 1, 2, 8)
    elif kind == "plate":
        ground = Counter(img.tobytes()).most_common(1)[0][0]
        img.paste(ground, (0, 0, *img.size))
        for i, label in enumerate(labels):
            write(img, 0, i * 12, ruler(label, 16), 15, 1, 4)
            write(img, 0, i * 12 + 6, "G-FORCE ANTI-GODZILLA", 3)
    else:
        ink = 1 if res == 2 else 3
        img.paste(0, (0, 0, *img.size))
        frame(img, ink)
        if res == 2:
            size, top, step = 4, 72, 48
        elif img.height == 64:  # VS splash
            size, top, step = 6, 16, 0
        else:
            size, top, step = 2, 4, 220 // len(labels)
        for i, label in enumerate(labels):
            write(img, 0, top + i * step, ruler(label, 256 // (size * 4)), ink, size, size * 4)
    return img


def picture_markers(game, entries):
    ids = {}
    for e in entries:
        ids.setdefault(e["res"], []).append(e["id"])
    edits = {}
    for res, names in ids.items():
        edits |= game.store(res, picture_marker(res, game.load(res), names))
    return edits


def main():
    src, moves = build.SRC.read_bytes(), script.load(script.MOVES)
    if sys.argv[1:] == ["--torture"]:
        out, rom = "torture.sfc", build.translate(src, torture(moves))
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        edits = picture_markers(pictures.Pictures(src), script.load(script.PICTURES))
        out, rom = "markers.sfc", build.translate(src, moves_markers(moves), edits)
    (movetext.ROOT / "work" / out).write_bytes(rom)
    print("wrote work/" + out)


if __name__ == "__main__":
    main()
