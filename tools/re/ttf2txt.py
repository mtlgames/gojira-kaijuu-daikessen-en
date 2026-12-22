"""A pixel TrueType font at its native size as a glyph sheet for movefont.load_font (made fonts/staff.txt; run once).

    python -X utf8 tools/re/ttf2txt.py FONT.ttf SIZE FIRST_ROW ROWS > sheet.txt

Prints the ASCII letters, cut to their ink from side to side, from row FIRST_ROW of the line on.
"""
import sys

from PIL import Image, ImageDraw, ImageFont


def main():
    path, size, first, rows = sys.argv[1], *map(int, sys.argv[2:5])
    font = ImageFont.truetype(path, size)
    glyphs = {}
    for char in map(chr, range(0x21, 0x7F)):
        img = Image.new("1", (size * 2, size * 2))
        draw = ImageDraw.Draw(img)
        draw.fontmode = "1"
        draw.text((4, 0), char, 1, font)
        left, top, right, bottom = img.getbbox()
        if top < first or bottom > first + rows:
            print(f"; {char} needs rows {top}-{bottom - 1}", file=sys.stderr)
        glyphs[char] = ["".join(".#"[img.getpixel((x, y)) > 0] for x in range(left, right)) for y in range(first, first + rows)]
    chars = list(glyphs)
    for i in range(0, len(chars), 12):
        block = chars[i:i + 12]
        print()
        print(" ".join(block))
        for row in range(rows):
            print(" ".join(glyphs[c][row] for c in block))


if __name__ == "__main__":
    main()
