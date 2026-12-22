"""Text drawn as graphics: every Japanese picture of the survey (docs/re/graphics.md) as an image, and back into its resource.

    python -X utf8 tools/pictures.py OUTDIR [--rom build/gojira_en.sfc] [RES ..]     one PNG per picture

Images are palette images holding the game's own colour numbers; only those may be used when drawing.

    kind    resources     size        colours
    screen  2, 19         256 x 256   16   title logo; stage names (NAMES: 16 rows of dots each, the first = random)
    quad    27-37, 46-56  256 x 64    4    VS splash names; staff pages are 256 x 224
    plate   67-77, 163    64 x 24     16   name plates
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

import lz
import m7pic
import resources

SCREENS, PLATES = (2, 19), (*range(67, 78), 163)
QUADS = (*range(27, 38), *range(46, 57))
ALL = (*SCREENS, *QUADS, *PLATES)
QUAD_TILES = 39  # resource
STAGES, STAGE_LISTS = 19, 20  # resources: the names as tiles and tilemap; as sprites on the stage card
NAMES, STAGE_ROWS = (128, 16), 10  # one stage name: x from 0, y = 16 * row
CARD_X = 56  # this x of a name is the middle of the stage card
BLANK = 0x4B  # tile
# 16 x 16 blocks (number of the top left tile) for the names: all but STAGE, the digits and the block of the blank tile.
STAGE_BLOCKS = [t for t in (*range(0x00, 0xA8, 2), *range(0xE0, 0xF0, 2)) if not t & 0x10 and t != BLANK & ~0x11]


def kind(res):
    return "screen" if res in SCREENS else "plate" if res in PLATES else "quad"


def read_tile(data):
    return bytes(sum((data[y * 2 + plane // 2 * 16 + plane % 2] >> 7 - x & 1) << plane for plane in range(4))
                 for y in range(8) for x in range(8))


def write_tile(dots):
    out = bytearray(32)
    for i, dot in enumerate(dots):
        for plane in range(4):
            out[i // 8 * 2 + plane // 2 * 16 + plane % 2] |= (dot >> plane & 1) << 7 - i % 8
    return bytes(out)


def colours(data):
    words = [data[i] | data[i + 1] << 8 for i in range(0, len(data), 2)]
    return [(w >> shift & 31) * 255 // 31 for w in words for shift in (0, 5, 10)]


def image(width, height, palette):
    img = Image.new("P", (width, height))
    img.putpalette(palette + [0] * (768 - len(palette)))
    return img


def cells(img):
    """The dots of each 8 x 8 cell, row by row."""
    for y in range(0, img.height, 8):
        for x in range(0, img.width, 8):
            yield img.crop((x, y, x + 8, y + 8)).tobytes()


def words(data):
    return [data[i] | data[i + 1] << 8 for i in range(0, len(data), 2)]


def paste(img, number, dots):
    img.paste(Image.frombytes("P", (8, 8), dots), (number % (img.width // 8) * 8, number // (img.width // 8) * 8))


class Pictures:
    """The pictures of one ROM image."""

    def __init__(self, rom):
        self.rom, self.slots = rom, resources.extents(rom)
        self.quads = m7pic.tile_quads(self.parts(QUAD_TILES)[1][1])

    def parts(self, res):
        start, end = self.slots[res]
        return resources.unpack(self.rom, start, end if end > start else len(self.rom))

    def load(self, res):
        parts = self.parts(res)
        if kind(res) == "quad":
            return m7pic.decode(parts[1][1], self.quads)
        tiles, palette = parts[1][1], colours(parts[3][1])
        if kind(res) == "plate":
            img, order = image(64, 24, palette), range(24)
        else:
            img, order = image(256, 256, palette), words(parts[2][1])
        for i, tile in enumerate(order):
            paste(img, i, read_tile(tiles[tile * 32:].ljust(32, b"\0")[:32]))
        return img

    def store(self, res, img):
        """{resource: parts} with `img` in it, for build.assemble's `edits`."""
        parts, old = self.parts(res), self.load(res)
        if img.mode != "P" or img.size != old.size or max(img.tobytes()) > (3 if kind(res) == "quad" else 15):
            raise ValueError(f"picture {res}: needs a palette image of {old.size} in the game's colour numbers")
        if res == STAGES:
            return self._stages(parts, list(cells(img)), list(cells(old)))
        if kind(res) == "quad":
            parts[1] = ("lz", m7pic.encode(img, self.quads))
        elif kind(res) == "plate":
            parts[1] = ("lz", b"".join(map(write_tile, cells(img))))
        else:
            parts[1:3] = self._screen(res, parts, list(cells(img)), list(cells(old)))
        return {res: parts}

    def _stages(self, parts, new, old):
        """The stage names are drawn twice: from the tilemap (VS set-up) and on the stage card as 16 x 16 sprites, whose
        lists in resource 20 name a block of 2 x 2 tiles each. So a changed name is cut into such blocks for both."""
        tiles, tilemap = bytearray(parts[1][1]), words(parts[2][1])
        lists = self.stage_lists()
        inside = {row * 32 + col for row in range(STAGE_ROWS * 2) for col in range(NAMES[0] // 8)}
        if any(new[i] != old[i] for i in range(len(new)) if i not in inside):
            raise ValueError("picture 19: only the stage names can be changed")

        def cell_rows(name):
            return [range((name * 2 + half) * 32, (name * 2 + half) * 32 + NAMES[0] // 8) for half in (0, 1)]

        changed = [n for n in range(STAGE_ROWS) if any(new[i] != old[i] for r in cell_rows(n) for i in r)]
        used = {tilemap[i] & ~0x11 for n in range(STAGE_ROWS) if n not in changed for r in cell_rows(n) for i in r}
        free = [t for t in STAGE_BLOCKS if t not in used]
        empty, numbers = read_tile(tiles[BLANK * 32:BLANK * 32 + 32]), {}
        for name in changed:
            upper, lower = cell_rows(name)
            drawn = [k for k in range(len(upper)) if new[upper[k]] != empty or new[lower[k]] != empty]
            for i in (*upper, *lower):
                tilemap[i] = BLANK
            pieces = []
            for k in range(drawn[0], drawn[-1] + 1, 2) if drawn else ():
                block = [new[row[k + side]] if k + side < len(upper) else empty for row in (upper, lower) for side in (0, 1)]
                if all(dots == empty for dots in block):
                    continue
                key = b"".join(block)
                if key not in numbers:
                    if not free:
                        raise ValueError(f"picture 19: the names need more than {len(STAGE_BLOCKS)} different 16 x 16 blocks")
                    numbers[key] = free.pop(0)
                for dots, (row, part, side) in zip(block, ((upper, 0, 0), (upper, 1, 1), (lower, 16, 0), (lower, 17, 1))):
                    t = numbers[key] + part
                    tiles[t * 32:t * 32 + 32] = write_tile(dots)
                    if k + side < len(row):
                        tilemap[row[k + side]] = t
                pieces.append(bytes(((k * 8 - CARD_X) & 0xFF, 0, numbers[key], 0)))
            if name:  # "random" has no card
                lists[name - 1] = pieces[::-1]
        parts[1:3] = [("lz", bytes(tiles)), ("lz", b"".join(w.to_bytes(2, "little") for w in tilemap))]
        return {STAGES: parts, STAGE_LISTS: [("raw", self._pack_lists(lists))] if changed else self.parts(STAGE_LISTS)}

    def stage_lists(self):
        """The sprites of each stage card: 4 bytes a piece, x and y from the middle of the name, block, attributes."""
        data = self.parts(STAGE_LISTS)[0][1]
        return [[data[at + 1 + k * 4:at + 5 + k * 4] for k in range(data[at])] for at in words(data[1:1 + data[0] * 2])]

    def _pack_lists(self, lists):
        """Byte 0 = number of lists, their offsets, the offset of the animation data; then the lists and that data."""
        data = self.parts(STAGE_LISTS)[0][1]
        animation = words(data[1 + len(lists) * 2:3 + len(lists) * 2])[0]
        offsets, body = bytearray(), bytearray()
        for block in [bytes([len(pieces)]) + b"".join(pieces) for pieces in lists] + [data[animation:]]:
            offsets += (3 + len(lists) * 2 + len(body)).to_bytes(2, "little")
            body += block
        return data[:1] + bytes(offsets + body)

    def _screen(self, res, parts, new, old):
        """New tiles take the numbers that only changed cells used, so all other cells and tiles stay as they are."""
        tiles, tilemap = bytearray(parts[1][1]), words(parts[2][1])
        changed = [i for i in range(len(new)) if new[i] != old[i]]
        kept = set(tilemap) - {tilemap[i] for i in changed} | {tilemap[i] for i in range(len(new)) if new[i] == old[i]}
        free = sorted({tilemap[i] for i in changed} - kept)
        numbers = {read_tile(tiles[t * 32:t * 32 + 32].ljust(32, b"\0")): t for t in sorted(kept, reverse=True)}
        need = [dots for dots in dict.fromkeys(new[i] for i in changed) if dots not in numbers]
        if len(need) > len(free):
            raise ValueError(f"picture {res}: {len(need)} different new cells, but only {len(free)} tiles are free")
        for dots, t in zip(need, free):
            numbers[dots] = t
            tiles[t * 32:t * 32 + 32] = write_tile(dots)
        for i in changed:
            tilemap[i] = numbers[new[i]]
        return [("lz", bytes(tiles)), ("lz", b"".join(w.to_bytes(2, "little") for w in tilemap))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("res", nargs="*", type=int)
    ap.add_argument("--rom", type=Path, default=lz.ROM)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    pictures = Pictures(a.rom.read_bytes())
    for res in a.res or ALL:
        pictures.load(res).save(a.out / f"{res:03d}.png")
    print(f"{len(a.res or ALL)} pictures -> {a.out.as_posix()}")


if __name__ == "__main__":
    sys.exit(main())
