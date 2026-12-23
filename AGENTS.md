# Gojira: Kaijuu Daikessen (SNES) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Setup:    `git config core.hooksPath tools/hooks` (once per clone; the pre-commit hook runs the check). Emulator and tools: `python -X utf8 "$(python tools/skill.py)/scripts/fetch_emu.py" mesen --version qa-3` (also `asar --version v1.91`, `flips --version v198`), then copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`
- Build:    `python -X utf8 build.py`        -> build/gojira_en.sfc (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint + `docs/polish.md`; the pre-commit hook runs this; `--full` adds the width gate and the story verdict)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/gojira_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Scenes:   `python -X utf8 tools/debug/regen.py [name or "glob_*" ..]` (cold boot to any screen by name, state + proof shot in `work/states/`; no names = all 109. Names: `tools/debug/scenes.tsv`)
- QA:       `python -X utf8 tools/tour.py` (all scenes and flows, English beside the original, sheets in `work/qa/tour/`), have the listed sheets reviewed (commands in `docs/status.md`), then `python -X utf8 tools/qa_check.py` (smoke, text coverage, centring, verdicts)
- Boxes:    `python -X utf8 tools/box_check.py` (every text has a measured box, `docs/boxes.tsv`; `--shoot` rebuilds and boots the marker ROM). Width of a move name: `python -X utf8 tools/movefont.py "Atomic Fire"`. Pictures to PNG: `python -X utf8 tools/pictures.py OUTDIR` (Japanese), `python -X utf8 tools/draw.py OUTDIR` (English, as the build draws them from `script/pictures.json`)
- Text:     `python -X utf8 tools/batches.py fix FILE.tsv` (id<TAB>English) edits `script/`; then `python -X utf8 tools/translate_check.py` (text, story verdict, pictures)
- Doctor:   `python -X utf8 tools/doctor_check.py` (phase-0 check: repo wiring, guard, build + smoke)
- Release:  `python -X utf8 tools/release.py --version X.Y` (every gate, then patch, re-apply, audit and zip in `release/`, 25 s; `--force` redoes a version; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Gojira - Kaijuu Daikessen (Japan).sfc` (HiROM + FastROM, 2.5 MiB, no battery save, no copier header; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Emulator: this repo's own copy in `tools/mesen/` (MesenCE QA fork, release `qa-3`, https://github.com/mtlgames/MesenCE/releases/download/qa-3/Mesen_qa-3_Windows.zip; gitignored; settings in `tools/emu-config/`). Also `tools/asar/`, `tools/flips/`; versions in each `SOURCE.txt`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Independent emulator runs and test groups go in parallel (separate `--out` folders); keep a check script to about a minute. Emulator slots are shared with other projects on this machine: a run may queue, don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
