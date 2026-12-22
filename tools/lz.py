"""The game's LZSS (decoder at $C0:884F) and its resource table at $C7:0000.

    python -X utf8 tools/lz.py dump work/res     unpack every resource: NNN_0.bin, NNN_1.bin .. plus index.tsv

Stream: one flag byte per 8 items, lowest bit first. Bit 1 = one literal byte. Bit 0 = a copy from the output:
  b >= $80            distance $100-(b|$C0) = 1..64, length 2 + bit 6 of b
  b <  $80, then o    distance $10000-((b|$F8)<<8|o) = 1..2048, length 2 + (b>>3)
  .. with b>>3 = 0    one more byte n: 0 ends the stream, else length 2 + n
Table: byte 'a', count, 0, then one 24-bit CPU address per resource.
"""
import functools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc"
TABLE = 0x70000


def decompress(data, pos):
    """Returns (output, position after the end marker). Raises ValueError on a stream that can't be real."""
    out = bytearray()
    while True:
        flags = data[pos]
        pos += 1
        for _ in range(8):
            bit, flags = flags & 1, flags >> 1
            if bit:
                out.append(data[pos])
                pos += 1
                continue
            b = data[pos]
            pos += 1
            if b >= 0x80:
                dist, length = 0x100 - (b | 0xC0), 2 + (b >> 6 & 1)
            else:
                dist = 0x10000 - ((b | 0xF8) << 8 | data[pos])
                pos += 1
                length = b >> 3
                if not length:
                    length = data[pos]
                    pos += 1
                    if not length:
                        return bytes(out), pos
                length += 2
            if dist > len(out):
                raise ValueError(f"copy from before the start at {pos:X}")
            for _ in range(length):
                out.append(out[-dist])
            if len(out) > 0x10000:
                raise ValueError(f"output over 64 KB at {pos:X}")


def longest(data, at):
    """(length, distance) of the longest earlier copy of data[at:], the nearest one of that length; (0, 0) if none."""
    best, n, lo = (0, 0), 2, max(0, at - 2048)
    while n <= 256 and at + n <= len(data):
        j = data.rfind(data[at:at + n], lo, at)  # the original packer never lets a copy overlap its own output
        if j < 0:
            break
        while n < 256 and at + n < len(data) and j + n < at and data[j + n] == data[at + n]:
            n += 1
        best = (n, at - j)
        n += 1
    return best


@functools.lru_cache(maxsize=None)
def compress(data):
    """The packer the game was made with: every stream in the ROM comes out byte for byte (tests/test_identity.py).

    Cached (so `data` must be bytes): all 250 streams take most of a minute."""
    items, at = [], 0  # (flag bit, bytes)
    while at < len(data):
        n, dist = longest(data, at)
        if n < 2 or n == 2 and dist > 64:
            # a 2-byte match 65-256 back has no short form: the original writes both bytes as they are
            count = 2 if n == 2 and dist <= 256 else 1
            items += [(1, data[at + k:at + k + 1]) for k in range(count)]
            at += count
            continue
        far = 0x800 - dist
        if n <= 3 and dist <= 64:
            code = bytes([0x80 | (n - 2) << 6 | 64 - dist])
        elif n <= 17:
            code = bytes([(n - 2) << 3 | far >> 8, far & 0xFF])
        else:
            code = bytes([far >> 8, far & 0xFF, n - 2])
        items.append((0, code))
        at += n
    items.append((0, b"\x07\xff\x00"))
    out = bytearray()
    for i in range(0, len(items), 8):
        group = items[i:i + 8]
        out.append(sum(bit << k for k, (bit, _) in enumerate(group)))
        out += b"".join(code for _, code in group)
    return bytes(out)


def table(rom):
    n = rom[TABLE + 1]
    ptrs = [int.from_bytes(rom[TABLE + 3 + i * 3:TABLE + 6 + i * 3], "little") & 0x3FFFFF for i in range(n)]
    return ptrs


def main():
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rom = ROM.read_bytes()
    ptrs = table(rom)
    rows = ["id\tptr\tend_gap\theader\tblocks"]
    for i, p in enumerate(ptrs):
        end = ptrs[i + 1] if i + 1 < len(ptrs) else None
        if rom[p:p + 2] == b"\x0b\x00":  # container: word offsets of tiles, tilemap, palette (LZ), then raw extras
            offs = [int.from_bytes(rom[p + k:p + k + 2], "little") for k in (0, 2, 4)]
            got = []
            for k, (o, kind) in enumerate(zip(offs, ("tiles", "map", "pal"))):
                try:
                    data, pos2 = decompress(rom, p + o)
                    (out / f"{i:03d}_{kind}.bin").write_bytes(data)
                    got.append(f"{kind}@{p + o:X}-{pos2:X}:{len(data):X}")
                except (ValueError, IndexError) as e:
                    got.append(f"{kind}@{p + o:X} {e}")
            rows.append(f"{i}\t{p:X}\t\t{rom[p:p + 11].hex()}\tcontainer {' '.join(got)}")
            continue
        pos, blocks, note = p + 3, [], ""
        while end is None or pos < end:
            try:
                data, pos2 = decompress(rom, pos)
            except (ValueError, IndexError) as e:
                note = f" stop@{pos:X}: {e}"
                break
            if end is not None and pos2 > end:
                note = f" overruns at {pos:X}"
                break
            (out / f"{i:03d}_{len(blocks)}.bin").write_bytes(data)
            blocks.append(f"{pos:X}:{len(data):X}")
            pos = pos2 + 1  # one byte (a type or count) sits before the next block
            if end is None or len(blocks) >= 4:
                break
        gap = "" if end is None else f"{end - pos:X}"
        rows.append(f"{i}\t{p:X}\t{gap}\t{rom[p:p + 3].hex()}\t{' '.join(blocks)}{note}")
    (out / "index.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(len(ptrs), "resources")


if __name__ == "__main__":
    main()
