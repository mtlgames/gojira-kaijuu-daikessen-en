# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started (phase 3, identity build, passed 2026-12-23). The build is still the unmodified game.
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
- **Next:** phase 4, extract: dump the 8 pages to `script/` as JSON (`id`, `ptr`, `jp`, `en`, `max`, one entry per move name, blink codes
  kept apart from the text), make `build.py` read them, never overwrite an existing `en`, and test the roundtrip and the coverage of
  `$C0:1234-1633`. The picture texts (survey in `docs/re/graphics.md`) can get rows there too, so the glossary covers them.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title will read GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
