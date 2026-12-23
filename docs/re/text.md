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
- **English (verified in-game):** `tools/movefont.py` draws each line in `fonts/moves.txt` (letters of any width) and cuts it into
  cells; `asm/moves.asm` loads the page's own cells into font cells `$20-$BF` (32 a line, 5 lines, one DMA a frame at `$C0:10B3`)
  before the typing starts, so the reader, timing and cursor are the game's own. Letters and text are in banks `$E8-$E9`
  (`$E8:2800` = pointers and pages); the loader sits where the old text was. No English in `script/moves.json` = none of this.
- **Line end:** the reader moved the column on after `FC` too, then `FD` blanks the cell there. After 13 cells that was column 32,
  the next row's first cell, in the portrait's frame (seen on Biollante's page). `asm/moves.asm` stops the step at `$C0:114F`.
- **Room:** 208 dots a line (13 cells; the 14th is for the cursor) and 5 lines a page, so on every page but Mechagodzilla's a name may
  take two lines (`\n` in `en`). Letters are 2 dots apart, 1 where a line only fits that way. "High-Temperature Geothermal
  Napalm" is 233 dots, over two lines; every other reference name in the glossary fits on one.
