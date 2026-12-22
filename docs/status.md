# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started (phase 5, engine spike and marker build, passed 2026-12-23). The build is still the unmodified
  game, because `script/` has no English yet.
- **Done:** phase 0; phase 1: `docs/re/` (start at its README), `tests/test_recon.py` proves the formats against the ROM.
  - The only string text is the move list: 8 pages, 33 moves. Everything else is pictures: title logo, 11 VS splash names, 11 staff
    pages, 11 name plates, the stage names. Full list: `docs/re/graphics.md`.
  - No earlier English patch was found. Toho's unreleased US title was "Godzilla: Destroy All Monsters" (D9).
- **Phase 2:** `tools/debug/warp.lua` reaches 109 scenes from a cold boot (list: `tools/debug/scenes.tsv`); `tools/debug/regen.py` proves
  them, with a state and a shot each in `work/states/`. The `moves_*` scenes are the string viewer. No battery save.
  - Emulator slots are shared with other projects: a run may queue for minutes. Name scenes or globs to run only those.
- **Phase 3:** `build.assemble(src, texts, edits)` writes every block back; without edits the ROM is byte-identical
  (`tests/test_identity.py`). A resource that outgrows its place moves to bank `$EA` and the ROM becomes 4 MB.
- **Phase 4:** `script/moves.json` holds the move list, `script/pictures.json` every text drawn as graphics (nothing in the build reads
  it: its English is the brief for the redraws).
- **Phase 5:** both kinds of text go in, proven with a marker build that shows an id in every box and no Japanese anywhere.
  - Move list: put English in `en` of `script/moves.json`, any case, `\n` for a second line; `build.py` does the rest (`tools/movefont.py`,
    `asm/moves.asm`, `fonts/moves.txt`). 208 dots a line; `python -X utf8 tools/movefont.py "Some Name"` prints a width. Checked in-game:
    all 8 pages, a page mixing English and Japanese lines, a two-line name, changing monster while a page loads or types.
  - Pictures: `tools/pictures.py` gives each one as an image, `Pictures.store(res, img)` gives the `edits` for `build.translate`.
  - Boxes: `docs/boxes.tsv`, measured; `tools/box_check.py --shoot` retakes the shots.
- **Next:** phase 6.
  - Moves: confirm the glossary's move names and write them into `script/moves.json` (titles are already English).
  - Pictures: choose where the redrawn images live (say `gfx/<res>.png` in the game's colour numbers), have `build.build` load them and
    pass them on as `edits`, then redraw all 36: notes in `docs/re/graphics.md` §Drawing them in English. The hard ones:
    - name plates, 64 x 24 dots: long epithets need `fonts/tiny.txt` on up to four lines (G-FORCE ANTI- / GODZILLA WEAPON / SUPER /
      MECHAGODZILLA), in the colour numbers the original letters use;
    - stage names: ten names in 51 blocks of 16 x 16, so narrow letters (about 5 dots each).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title will read GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
