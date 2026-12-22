# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator, not started (phase 7, insert, fit, check, passed 2026-12-23). The build is fully English.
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
- **Phase 7:** `tools/check.py --full` is the check (13 s). `tests/test_writes.py`: writes only where the build means to, no reader of the
  old move list left, no jump into a hook. `tests/test_draw.py` measures centring. `docs/polish.md`: 8 notes, all fixed or waived.
- **Next:** phase 8 (the skill's `references/emulator-qa.md`).
  - Copy `$SKILL/assets/visual-qa-brief.md` to `docs/`. Make contact sheets of all 109 scenes from a cold boot of the current build, with
    Japanese twins from `rom/` (`tools/debug/regen.py --rom .. --out ..`), move lists and pictures zoomed.
  - Verdicts with the skill's `vqa.py` and the review agent (D8), then `qa_gate.py check`; phase 8's `check` in `status.json` still holds a
    `$SKILL` placeholder, so set it to a command that runs from the repo root.
  - `textcover.py`: the only strings are the 8 move pages (`moves_*` scenes). Stress saves: the game has no battery save.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. For information: the title reads GODZILLA / DESTROY ALL MONSTERS (D9 in `docs/decisions.md`);
  say so if you'd rather keep the Japanese logo.
