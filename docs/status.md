# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: v1.0 is published (2026-12-24, GitHub release `v1.0`). All phases are done; the game is fully English.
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
- **Phase 8:** `tools/tour.py` boots both ROMs cold to all 109 scenes and through 13 flows, and makes EN|JP sheets; `tools/qa_check.py`
  is the check (12 s): smoke, all 41 move texts shown, centring measured on 54 screens, nothing but the texts differs from the original
  (109 screens, 270 frames of the move list), a verdict on every sheet, polish list closed. Fixed on the way: a full-width move name
  blanked a tile of the portrait's frame, "Cooperation" lay under Mothra's wing, narrow plate letters, Super Mechagodzilla's plate.
  - After a change to the build, from the repo root in bash: `S="$(python tools/skill.py)/scripts"`; `python -X utf8 tools/tour.py` (about
    3 minutes, 30 s if the ROM is the same); `python -X utf8 $S/qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir work/qa/chunks`;
    `python -X utf8 $S/vqa.py claude:claude-opus-5-6:high work/qa/chunks/chunk_<new>*.txt --verdicts work/qa/verdicts --glossary glossary.md
    --passes 2 --jobs 6`; then `tools/qa_check.py`. Sheets with unchanged pixels keep their verdict. No `--jp`: the sheets are pairs already.
  - No stress saves: the game has no battery save, no names to enter and no lists that grow.
- **Phase 9:** `python -X utf8 tools/release.py --version 1.0 --force` runs every gate, then writes
  `release/Gojira_Kaijuu_Daikessen_EN_v1.0.zip` (BPS patch + README from `docs/patch/README.md`; 25 s). ROM SHA-1
  `97eb2322fa786facf3afceb6c4bd5a7b927fd9d9`. Four agent playtests from a cold boot (normal, expert to the Gotengo, VS with the secret
  code, one without cheats): no issues, `docs/bugs.md`; brief for the next one: `docs/playtester-brief.md`.
- **Human QA:** the user opened a session on the v1.0 build (2026-12-24) and filed no reports.
- **Next:** player bug reports (`gh issue list --label bug`). `tools/clean.py` was run after publishing: build and emulator downloads are
  gone, so start with Setup and Build in `AGENTS.md`. After any change to the build: the phase 8 steps above, then the release command
  with a new version number; publish it only when the user says so.
- **Open bugs:** none.
- **Waiting on the user:** nothing. Not tested on a real console.
