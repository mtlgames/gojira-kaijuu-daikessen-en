# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started (phase 4, extract, passed 2026-12-23). The build is still the unmodified game.
- **Done:** phase 0; phase 1: `docs/re/` (start at its README), `tests/test_recon.py` proves the formats against the ROM.
  - The only string text is the move list: 8 pages at `$C0:1244-1633` (`tools/movetext.py`). Everything else is pictures: title logo,
    11 VS splash names, 11 staff pages, 11 name plates, the stage names. Full list: `docs/re/graphics.md`.
  - The ROM has no free space; it expands to 4 MB, and a probe build with data in bank `$E8` works (`tools/re/probe_build.py`).
  - No earlier English patch was found. Toho's unreleased US title was "Godzilla: Destroy All Monsters" (D9).
- **Phase 2:** `tools/debug/warp.lua` reaches 109 scenes from a cold boot (list: `tools/debug/scenes.tsv`); `tools/debug/regen.py` proves
  them, with a state and a shot each in `work/states/`. Every Japanese picture and all 8 move list pages have a scene. The `moves_*`
  scenes are the string viewer. No battery save, so no save editor. The timings in warp.lua are for the original; if a longer English
  move list types out more slowly, raise the wait in `moves_*`.
  - The run takes 1.5 to 5 minutes: emulator slots are shared with other projects. Name scenes or globs to run only those.
- **Phase 3:** `build.py` blanks the move list and the whole resource area, then writes both back from unpacked data with new pointers
  and checksum; without edits the ROM is byte-identical (`tests/test_identity.py`). `lz.compress` matches the game's own packer.
  - To change something: `build.assemble(src, texts, edits)`; `edits` = `{resource id: parts}` from `tools/resources.py`. A resource that
    outgrows its place moves to bank `$E8` and the ROM becomes 4 MB; booted with `tools/re/probe_build.py`.
  - Move list pages must still fit `$C0:1244-1633` together; `assemble` raises if they don't. Moving them is phase 5 work.
- **Phase 4:** `script/moves.json` holds the 41 lines of the move list (8 titles, 33 moves), blink codes apart in `before`/`after`;
  `tools/script.py dump` rewrites it from the ROM and keeps `en` and `notes`. `build.py` reads it: a line with `en` goes in as English, but
  `tbl/jp.tbl` only has capitals, so English in mixed case needs the phase 5 font first. `script/pictures.json` lists every text drawn as
  graphics, line by line with the staff names (typed from the pictures; nothing reads it but the tests yet).
- **Next:** phase 5: the move list in English letters. Two 8-dot letters fit a cell (28 a line, `docs/re/text.md`); the longest name in
  the glossary has 34, so decide between a narrower font and a second line. The pages must also grow past `$C0:1244-1633` (move them to
  bank `$E8`; the reader is `$C0:0DC6`). Then the marker build (`[id]` on every line), and the measured boxes for `boxes.py`: `move_*`
  from the game, and each `box` in `pictures.json` (title_logo, stage_name, vs_splash, staff, name_plate) from its proof shot.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title will read GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
