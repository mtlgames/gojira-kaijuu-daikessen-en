# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check, not started (phase 6, translate, passed 2026-12-23). The build is fully English already.
- **Done:** phase 0; phase 1: `docs/re/` (start at its README), `tests/test_recon.py` proves the formats against the ROM.
  - The only string text is the move list: 8 pages, 33 moves. Everything else is pictures: title logo, 11 VS splash names, 11 staff
    pages, 11 name plates, the stage names. Full list: `docs/re/graphics.md`.
  - No earlier English patch was found. Toho's unreleased US title was "Godzilla: Destroy All Monsters" (D9).
- **Phase 2:** `tools/debug/warp.lua` reaches 109 scenes from a cold boot (list: `tools/debug/scenes.tsv`); `tools/debug/regen.py` proves
  them, with a state and a shot each in `work/states/`. The `moves_*` scenes are the string viewer. No battery save.
  - Emulator slots are shared with other projects: a run may queue for minutes. Name scenes or globs to run only those.
- **Phase 3:** `build.assemble(src, texts, edits)` writes every block back; without edits the ROM is byte-identical
  (`tests/test_identity.py`). A resource that outgrows its place moves to bank `$EA`; the English ROM is 4 MB.
- **Phase 4:** `script/moves.json` holds the move list, `script/pictures.json` every text drawn as graphics.
- **Phase 5:** move names are drawn by `tools/movefont.py` + `asm/moves.asm` (208 dots a line); boxes measured in `docs/boxes.tsv`.
- **Phase 6:** all 136 Japanese texts have English; `glossary.md` is confirmed and binding.
  - The build draws all 36 pictures from `script/pictures.json` (`tools/draw.py`: places, sizes and fonts in the tables at its top;
    fonts and licences in `docs/fonts.md`). `tests/test_draw.py` checks that each one is redrawn and lands in the ROM as drawn.
  - Reviews by the review agent (text and story pass): no Critical or Important. Reports in `work/review/`, verdict in `work/qa/story/`.
    After any edit to `script/`, the story pass needs a new review: `tools/translate_check.py` says so.
  - Looked at in-game from a cold boot, all 109 scenes: `work/en/` (made with `tools/debug/regen.py --out work/en`).
- **Next:** phase 7.
  - `romdiff.py` check: writes only in the resource table and blocks, the move list, the code hook of `asm/moves.asm`, the header and
    the new banks from `$E8`. Make it a test, then set phase 7's `check` in `status.json` (say `python -X utf8 tools/check.py`).
  - `docs/polish.md` with the reviewers' Minor notes, each fixed or waived: those left are taste (Radioactive Sap, Desto-Fire, Osaka Castle
    Grounds, Advertising), reasons in `glossary.md` and D11-D12.
  - `inkbox.py` and `rectcover.py` where they add something to `tests/test_draw.py`.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title reads GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
