"""The 193 resources behind the table at $C7:0000, unpacked and packed again.

A resource becomes a list of (kind, bytes) parts, in ROM order (docs/re/compression.md):
  container   ("head", 5 bytes), three ("lz", unpacked) = tiles, tilemap, palette, ("raw", rest)
  tiles       ("raw", 01 + tile count), ("lz", tiles), then with a palette ("raw", colour rows), ("lz", palette)
  the rest    ("raw", everything): sprite layouts, animation tables, raw sprites
"""
import lz

CONTAINER = b"\x0b\x00"


def extents(rom):
    """(start, end) of each resource; the last one runs to the end of the original ROM."""
    ptrs = lz.table(rom)
    return list(zip(ptrs, ptrs[1:] + [0x280000]))


def _stream(rom, pos, end):
    """(unpacked, next position), or None when there is no LZ stream at pos (layouts can look like an empty one)."""
    try:
        data, after = lz.decompress(rom, pos)
    except (ValueError, IndexError):
        return None
    return (data, after) if data and after <= end else None


def unpack(rom, start, end):
    if rom[start:start + 2] == CONTAINER:
        parts, pos = [("head", rom[start + 6:start + 11])], start + 11
        for k in (0, 2, 4):
            assert pos == start + int.from_bytes(rom[start + k:start + k + 2], "little"), f"gap in {start:X}"
            data, pos = lz.decompress(rom, pos)
            parts.append(("lz", data))
        assert pos <= end
    else:
        first = _stream(rom, start + 3, end) if rom[start] == 1 else None
        if not first:
            return [("raw", rom[start:end])]
        parts, pos = [("raw", rom[start:start + 3]), ("lz", first[0])], first[1]
        second = _stream(rom, pos + 1, end) if pos < end else None
        if second:
            parts += [("raw", rom[pos:pos + 1]), ("lz", second[0])]
            pos = second[1]
    if pos < end:
        parts.append(("raw", rom[pos:end]))
    return parts


def pack(parts):
    blobs = [lz.compress(bytes(data)) if kind == "lz" else bytes(data) for kind, data in parts]
    if parts[0][0] != "head":
        return b"".join(blobs)
    offsets, at = b"", 6 + len(blobs[0])
    for blob in blobs[1:4]:
        offsets += at.to_bytes(2, "little")
        at += len(blob)
    return offsets + b"".join(blobs)
