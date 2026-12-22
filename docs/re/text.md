# Text: the move list

The only string text in the game is the move list that types itself out on PLAYERS MONSTER SELECT (normal game). All other
Japanese is pictures ([graphics.md](graphics.md)).

**Verified** by `tools/movetext.py` (all 8 pages decode, encode back byte for byte, no gap from `$C0:1244` to `$C0:1633`)
and by a changed move name showing in-game (`tools/re/probe_build.py`, booted).

The text to translate is in `script/moves.json`, written by `tools/script.py dump` and read by `build.py`.

- **Pointers:** 8 words at `$C0:1234`, bank `$C0`, in cursor order: Godzilla, Anguirus, King Ghidorah, Gigan, Megalon,
  Mechagodzilla, Biollante, Mothra. The three VS-only characters have no page.
- **Encoding:** one byte per cell of the font in resource 7; tilemap word = code * 2, palette 0. Table: `tbl/jp.tbl`.
  `06-1F` = A-Z, one row high (the red English name). `20-F0` = two rows high: the lower half is code + 8, so only
  codes with bit 3 clear are glyphs. `01` = space, `A4` = a second copy of ス (used once, in スペースビーム).
- **Control codes** (no arguments): `FF` cursor on, `FE` cursor off (pairs of them make the blinking pauses),
  `FC` end of a name line, `FD` next move (two rows down, back to column `$12`), `00` end of page. Cells `F1`/`F2` are the
  white and red cursor blocks, `F3` is blank.
- **Reader:** `$C0:0DC6` handles one byte (X = offset from `$C0:1234`), called only from `$C0:10F5`, `1139`, `1145` (upper and
  lower half). `$C0:0E4D` writes the cell to the tilemap buffer `$7E:C000`, which is sent to VRAM `$0000` every frame. State:
  `$1CB4` row, `$1CB5` column, `$1CC0` half offset, `$1CC1` text position, `$1CC3` cursor cell.
- **Screen:** BG mode 5 (512 dots wide, BG1 tiles at VRAM word `$4000`, map at `$0000`). A cell is 16 x 8 hi-res dots, a glyph
  16 x 16. The text starts at column `$12` row 9 and has columns `$12-$1F` (14 cells = 224 hi-res dots) and rows 9-20: the name
  plus up to 5 moves.
- **For English:** the longest page has 5 moves of 1 line each. At 8 hi-res dots a letter, two letters fit in a cell: 28 letters
  a line, enough for every full move name (longest reference name: "High-Temperature Geothermal Napalm", 34, needs a
  second line or a 6-dot font). Rows are free too: 5 moves use 10 of 11 rows after the name.
