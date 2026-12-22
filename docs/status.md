# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started (phase 2, debug tool, passed 2026-12-23). The build is still the unmodified game.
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
- **Next:** phase 3, identity build: unpack every resource, the move list and the table with `tools/lz.py`, `tools/movetext.py` and
  `tools/m7pic.py`, repack unedited, and test that the ROM comes out byte-identical. `tools/lz.py` only unpacks so far: it needs a
  packer, and an unedited resource should keep its original stream.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title will read GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
