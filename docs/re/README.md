# Reverse-engineering notes

One file per subsystem. Every finding is marked **verified** (with how) or **guess** (with why); promote a guess before
code depends on it. Addresses are for the dump in `rom.sha1`. HiROM: CPU `$C0:0000` = file offset `000000`.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | the move list: the only string text; encoding, control codes, pointers, reader | verified |
| [compression.md](compression.md) | LZSS, the 193-entry resource table, containers, quadrant pictures, free space | verified |
| [graphics.md](graphics.md) | graphics-text survey: every Japanese picture, its resource and screen | verified (static + tour) |
| [engine.md](engine.md) | main loop, mode variables, tasks, screen routines, secret codes, how to force a screen | mostly verified |

Tools: `tools/lz.py` (unpack, pack), `tools/resources.py` (resources as parts), `tools/movetext.py` (text), `tools/m7pic.py` (splash and staff pictures),
`tools/pictures.py` (every Japanese picture as an image and back), `tools/movefont.py` + `asm/moves.asm` (English move list), `tools/re/`
(flow-following disassembler, execution / ROM-read / resource logs, contact sheets), `tools/debug/` (warps to every screen).
`tests/test_recon.py` checks the facts here against the ROM.
