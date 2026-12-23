"""The English pictures: draws every text of script/pictures.json into its picture, for the build.

    python -X utf8 tools/draw.py OUTDIR     one PNG per picture, in the ROM's own colours

The English of an entry is the text as drawn, except that logo, splash names and plates are set in capitals. How each kind
looks (font, place, size) is in the tables below; fonts are in fonts/ (docs/fonts.md). A text that doesn't fit its box is an
error. A picture without English in the script stays Japanese.
"""
import sys
from collections import Counter
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import lz
import movefont
import pictures
import script

FONTS = movefont.ROOT / "fonts"
FINE = 8  # big lettering is drawn this many times larger, then scaled down

# Title logo, resource 2: colour numbers. Dark reds soften the edges, the subtitle runs from red to yellow.
RED, EDGES = 1, ((0.15, 0), (0.35, 3), (0.55, 2), (0.75, 4), (0.92, 5))  # coverage below the limit -> colour
RAMP = (1, 6, 7, 8, 9, 10, 11, 12, 13)
LOGO = (24, 64, 208, 64)  # x, y, width, height of GODZILLA; all three start on a cell, as the logo may use 253 different ones
SUBTITLE = ((32, 136, 192, 21), (32, 160, 192, 21))  # its two lines

# VS splash: resource -> font, lean (dots to the right at the top per dot of height), extra weight (slab: how far the corners
# stick out), one box per line.
LETTER_GAP = 14  # between the letters of a TrueType font, in 400ths of its size
ONE, TWO = ((10, 5, 236, 53),), ((40, 2, 176, 28), (10, 33, 236, 28))
SPLASH = {
    27: ("slab", 0, 0, ((20, 5, 216, 53),)),
    28: ("slab", 0, 0, ((20, 5, 216, 53),)),
    29: ("slab", 0, 0, ((68, 2, 120, 28), (24, 33, 208, 28))),
    30: ("Shojumaru-Regular", 0, 4, ((44, 5, 168, 53),)),
    31: ("slab", 0, 1.6, ((20, 5, 216, 55),)),
    32: ("slab", 0, 0, ONE),
    33: ("TradeWinds-Regular", 0, 8, ONE),
    34: ("ChangaOne-Regular", 0, 0, ((30, 5, 196, 53),)),
    35: ("slab", 0.25, 0, ONE),
    36: ("slab", 0.25, 0, TWO),
    37: ("BlackOpsOne-Regular", 0, 0, ((20, 5, 216, 53),)),
}
FILL, OUTLINE = 1, 2

# Staff pages. Texts of an entry list, in script order: (x, y) of the top left corner. INK is white on screen.
INK, STAFF_GAP, STAFF_SPACE = 1, 1, 5
CENTRE = None  # as x: centred on the page
STAFF = {
    46: [(CENTRE, 88)],
    47: [(116, 16), (140, 40), (116, 72), (140, 96), (140, 120), (116, 152), (140, 176)],
    # Below row 104 Mothra's wings stay clear of the left column; 協力 was short enough for the row above.
    48: [(12, 105), (18, 127), (132, 127), (18, 147), (132, 147), (18, 167), (132, 167), (18, 187), (132, 187)],
    49: [(112, 16), (128, 40), (128, 64), (128, 88), (112, 120), (128, 144), (128, 168), (128, 192)],
    50: [(12, 136), (18, 160), (152, 160), (18, 184), (152, 184)],
    51: [(112, 8), (140, 32), (140, 56), (140, 80), (112, 112), (140, 136), (112, 168), (140, 192)],
    52: [(16, 32), (40, 56), (40, 80), (40, 104), (40, 128), (40, 152)],
    53: [(112, 48), (128, 72), (128, 96), (128, 120), (128, 144)],
    54: [(32, 144), (60, 168)],
    55: [(14, 112), (14, 136), (14, 168)],
    56: [(14, 112), (14, 136), (14, 168)],
}
# What the Japanese covers on pages that keep something of the original (STAFF, the makers' logos, the button codes).
KEPT = {46: [(0, 80, 256, 32)], 55: [(0, 104, 104, 56), (0, 160, 256, 26)], 56: [(0, 104, 104, 56), (0, 160, 256, 26)]}

STAGE_INK, STAGE_SHADOW, STAGE_SPACE = 1, 7, 3
PLATE_SPACE = 3


# --- big lettering

@cache
def slab():
    """{letter: (width, [(solid, points), ..])} of fonts/slab.txt"""
    letters, shapes = {}, None
    for line in (FONTS / "slab.txt").read_text(encoding="utf-8").splitlines():
        head, *rest = line.split() or [";"]
        if head in "+-":
            shapes.append((head == "+", [tuple(map(float, p.split(","))) for p in rest]))
        elif head != ";":
            shapes = []
            letters[head] = (float(rest[0]), shapes)
    return letters


def flared(points, wide, much):
    """The polygon with top and bottom of its letter pulled in towards the middle, so the corners stick out."""
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        for i in range(12):
            x, y = x0 + (x1 - x0) * i / 12, y0 + (y1 - y0) * i / 12
            out.append((x, y + much * (6 - y) / 6 * (1 - (2 * x / wide - 1) ** 2)))
    return out


def slab_line(text, scale, flare=0):
    """Slab capitals 12 * scale high."""
    letters, between, space = slab(), 0.9, 4
    total = sum(space if c == " " else letters[c][0] + between for c in text) - between
    img = Image.new("L", (round(total * scale), 12 * scale))
    draw, x = ImageDraw.Draw(img), 0
    for char in text:
        if char == " ":
            x += space
            continue
        wide, shapes = letters[char]
        for solid, points in shapes:
            points = flared(points, wide, flare) if flare else points
            draw.polygon([((x + px) * scale, py * scale) for px, py in points], fill=255 if solid else 0)
        x += wide + between
    return img


def font_line(text, name, weight):
    """A line in a TrueType font, cut to its ink; weight thickens the strokes and keeps the letters that much further apart."""
    font = ImageFont.truetype(str(FONTS / "ofl" / f"{name}.ttf"), 400)
    img = Image.new("L", (400 * len(text), 800))
    draw, x = ImageDraw.Draw(img), 100
    for char in text:
        left, _, right, _ = font.getbbox(char, stroke_width=weight)
        draw.text((x - left, 100), char, 255, font, stroke_width=weight, stroke_fill=255)
        x += right - left + LETTER_GAP
    return img.crop(img.getbbox())


def fitted(img, width, height, lean=0.0):
    """Coverage 0-255 of the lettering, leaning, stretched to the box."""
    if lean:
        extra = round(img.height * lean)
        img = img.transform((img.width + extra, img.height), Image.Transform.AFFINE, (1, lean, -extra, 0, 1, 0))
    return img.resize((width, height), Image.Resampling.BOX)


def splash(img, texts, res):
    font, lean, weight, boxes = SPLASH[res]
    lines = texts[0].upper().split(" ") if len(boxes) > 1 else [texts[0].upper()]
    if len(lines) != len(boxes):
        raise ValueError(f"picture {res}: {texts[0]!r} doesn't make {len(boxes)} lines")
    solid = Image.new("L", img.size)
    for line, (x, y, width, height) in zip(lines, boxes):
        raw = slab_line(line, 5 * FINE, weight) if font == "slab" else font_line(line, font, weight)
        solid.paste(fitted(raw, width, height, lean).point(lambda v: 255 * (v > 127)), (x, y))
    dots = solid.load()

    def inside(x, y):
        return 0 <= x < img.width and 0 <= y < img.height and dots[x, y]

    for y in range(img.height):
        for x in range(img.width):
            edge = not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            img.putpixel((x, y), 0 if not dots[x, y] else OUTLINE if edge else FILL)
    return img


def logo(img, texts, _res):
    img.paste(0, (0, 0, *img.size))
    title, subtitle = (t.upper() for t in texts)
    words = subtitle.split(" ")
    for i, (line, (x, y, width, height)) in enumerate(zip((title, words[0] + " " + words[1], words[2]), (LOGO, *SUBTITLE))):
        shape = fitted(slab_line(line, 5 * FINE), width, height)
        for row in range(height):
            colour = RAMP[row * len(RAMP) // height] if i else RED
            for col in range(width):
                part = shape.getpixel((col, row)) / 255
                img.putpixel((x + col, y + row), next((c for limit, c in EDGES if part < limit), colour))
    return img


# --- pixel fonts

@cache
def pixel_font(name):
    return movefont.load_font(FONTS / f"{name}.txt")


def pixel_width(text, font, space, gap=1):
    return sum(space if c == " " else len(pixel_font(font)[c][0]) + gap for c in text) - gap


def pixel_dots(text, font, space, gap=1):
    """(x, y) of every dot of the text."""
    x = 0
    for char in text:
        if char == " ":
            x += space
            continue
        glyph = pixel_font(font)[char]
        yield from ((x + i, y) for y, row in enumerate(glyph) for i, dot in enumerate(row) if dot == "#")
        x += len(glyph[0]) + gap


def staff(img, texts, res):
    for x, y, width, height in KEPT.get(res, [(0, 0, *img.size)]):
        img.paste(0, (x, y, x + width, y + height))
    for text, (x, y) in zip(texts, STAFF[res], strict=True):
        width = pixel_width(text, "staff", STAFF_SPACE, STAFF_GAP)
        x = (img.width - width) // 2 if x is CENTRE else x
        right = 104 if res in (55, 56) and y < 160 else 250
        if x + width > right:
            raise ValueError(f"picture {res}: {text!r} ends at {x + width}, only {right} dots are free")
        for dx, dy in pixel_dots(text, "staff", STAFF_SPACE, STAFF_GAP):
            img.putpixel((x + dx, y + dy), INK)
    return img


def stages(img, texts, _res):
    width, height = pictures.NAMES
    img.paste(0, (0, 0, width, height * len(texts)))
    for row, text in enumerate(texts):
        dots = {(x + 2 - (y + 2) // 4, y) for x, y in pixel_dots(text, "stage", STAGE_SPACE)}
        left, right = min(x for x, _ in dots), max(x for x, _ in dots) + 2  # the shadow is one dot wider
        start = pictures.CARD_X - (right - left) // 2
        if start + right - left > width:
            raise ValueError(f"picture 19: {text!r} is {right - left} dots wide, the box holds {width}")
        for add, colour in ((1, STAGE_SHADOW), (0, STAGE_INK)):
            for x, y in dots:
                img.putpixel((start + x - left + add, row * height + 2 + y + add), colour)
    return img


def wrapped(text, width):
    """The epithet in as few lines as fit, broken at spaces and after hyphens."""
    lines = [""]
    for word in text.replace("-", "- ").split(" "):
        line = lines[-1] + ("" if lines[-1][-1:] in ("", "-") else " ") + word
        if lines[-1] and pixel_width(line, "tiny", PLATE_SPACE) > width:
            lines.append(word)
        else:
            lines[-1] = line
    return lines


def plate(img, texts, res):
    """Epithet above, name below, in the colours the Japanese has them in. The placeholder (163) has only a name."""
    ground = Counter(img.tobytes()).most_common(1)[0][0]

    def ink(top, bottom):
        counts = Counter(img.crop((0, top, img.width, bottom)).tobytes()) or Counter(img.tobytes())
        return next((c for c, _ in counts.most_common() if c != ground), ground)

    small, big = ink(0, 9), ink(12, 24)
    epithet, name = wrapped(texts[0].upper(), img.width) if len(texts) > 1 else [], texts[-1].upper()
    fits = [font for font in ("plate", "plate_narrow") if pixel_fits(name, font, img.width)]
    if fits:
        top, step, under = (3, 6, 12) if len(epithet) == 1 else (1, 6, 13)
        lines = [(t, "tiny", small, top + i * step) for i, t in enumerate(epithet)] + [(name, fits[0], big, under)]
    else:
        lines = [(t, "tiny", small, i * 6) for i, t in enumerate(epithet)]
        lines += [(t, "tiny", big, 12 + i * 6) for i, t in enumerate(name.split(" "))]  # one row stays free below
    img.paste(ground, (0, 0, *img.size))
    for text, font, colour, y in lines:
        width = pixel_width(text, font, PLATE_SPACE)
        if width > img.width or y + 5 > img.height:
            raise ValueError(f"picture {res}: {text!r} doesn't fit the plate")
        for dx, dy in pixel_dots(text, font, PLATE_SPACE):
            img.putpixel(((img.width - width) // 2 + dx, y + dy), colour)
    return img


def pixel_fits(text, font, width):
    return set(text) <= set(pixel_font(font)) | {" "} and pixel_width(text, font, PLATE_SPACE) <= width


# --- all of them

def painter(res):
    if res == 2:
        return logo
    if res == pictures.STAGES:
        return stages
    if res in SPLASH:
        return splash
    return plate if pictures.kind(res) == "plate" else staff


def draw_all(game, entries):
    """{resource: image} for every picture whose texts all have English."""
    texts = {}
    for e in entries:
        texts.setdefault(e["res"], []).append(e["en"])
    for res, lines in texts.items():
        if any(lines) and not all(lines):
            raise ValueError(f"picture {res}: some of its texts have no English")
    return {res: painter(res)(game.load(res), lines, res) for res, lines in texts.items() if all(lines)}


def edits(rom, entries):
    """The redrawn resources, for build.assemble."""
    game, out = pictures.Pictures(rom), {}
    for res, img in draw_all(game, entries).items():
        out |= game.store(res, img)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    drawn = draw_all(pictures.Pictures(lz.ROM.read_bytes()), script.load(script.PICTURES))
    for res, img in drawn.items():
        img.save(out / f"{res:03d}.png")
    print(f"{len(drawn)} pictures -> {out.as_posix()}")


if __name__ == "__main__":
    main()
