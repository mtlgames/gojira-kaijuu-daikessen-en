# Compression, resources, free space

## LZSS (`$C0:884F`) - verified
Decoder in `tools/lz.py`; every stream in the table ends exactly where the next one starts, and a re-stored stream loads
in-game (`tools/re/probe_build.py`). Source pointer in `$34-$36`, output always to `$7F:0000`, length returned in Y.
One flag byte per 8 items, lowest bit first: 1 = literal; 0 = copy (short 1-64 back, or 1-2048 back; lengths and the end
marker are in the tool's docstring). An all-literal stream (`FF` + 8 bytes ..) is valid.

## Resource table (`$C7:0000`) - verified
Byte `61`, count (193), `00`, then 24-bit addresses. `$C0:8723` turns an id in A into the pointer at `$40-$42`. All loaders go
through it, so moving a resource means changing one table entry. Verified by moving 27 and 47 to bank `$E8`.
Kinds, by the first bytes:

| Start | Kind | Loader |
|---|---|---|
| `01 lo hi` | LZ tiles from +3, then one byte (palette count) and an LZ palette | `$C0:88E3`, `88F0`, `88FA`, `8901`, `55DD` (tiles only) |
| `0B 00` | container: words at +0, +2, +4 = offsets of LZ tiles, LZ tilemap, LZ palette | `$C0:8571`, `857E`, `508B` |
| `nn` + words | sprite layouts: offsets to lists of sprite pieces, uncompressed | `$C0:8F06` |
| ids 152-161, 172-181 | monster animation tables and raw 4bpp sprites, sent straight to VRAM | `$C0:2F71`, `DA82` |

## Quadrant pictures - verified
Resource 39 is 256 Mode 7 tiles holding every 2x2 pattern of 4 colours. Splash names (27-38) and staff pages (46-56) are
Mode 7 tilemaps 128 bytes wide over those tiles, so each byte is 2x2 dots of 2 bits. Splash names are 256 x 64 dots (VS,
38: 256 x 32), staff pages 256 x 224. `tools/m7pic.py` converts both ways without loss: no font or tile limit applies.

## Sound
`$C3:0000` is the same kind of table (178 entries) for the MIDI-style sound driver at `$C0:99xx`. No text.

## Free space - verified
The ROM is full: the longest run of `00`/`FF` is 465 bytes, all inside sprite data. The header already declares 4 MB, so the
build expands to 4 MB and uses banks `$E8-$FF` (1.5 MB). A probe build with data in `$E8` boots and draws it.
