# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started (phase 1, research and recon, passed 2026-12-23). The build is still the unmodified game.
- **Done:** phase 0; phase 1: `docs/re/` (start at its README), `tests/test_recon.py` proves the formats against the ROM.
  - The only string text is the move list: 8 pages at `$C0:1244-1633` (`tools/movetext.py`). Everything else is pictures: title logo,
    11 VS splash names, 11 staff pages, 11 name plates, the stage names. Full list: `docs/re/graphics.md`.
  - The ROM has no free space; it expands to 4 MB, and a probe build with data in bank `$E8` works (`tools/re/probe_build.py`).
  - No earlier English patch was found. Toho's unreleased US title was "Godzilla: Destroy All Monsters" (D9).
- **Next:** phase 2: turn `tools/debug/force.lua` into scene warps for `scene_states.py regen` (`tools/debug/scenes.tsv`). `docs/re/engine.md`
  has the mode variables and which values already reach the ending, enemy select, VS select and continue. Still to reach: a VS
  fight for all 11 characters, the VS stage select (stage names in resource 19), the screen after a won fight, both last pages with a
  code, and the move list of every monster. The codes from Toho Kingdom in `engine.md` may help (not tried yet).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title will read GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
