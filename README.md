# Gojira: Kaijuu Daikessen English translation

Unofficial English fan translation of **Gojira: Kaijuu Daikessen** (ゴジラ 怪獣大決戦; Super Famicom, Toho, 1994): the
source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

Complete: the game is fully in English.

| Part | Status |
|---|---|
| Title logo | English (new lettering: Godzilla / Destroy All Monsters) |
| Move lists on the monster select (33 moves) | English |
| Name plates and the big names before a fight | English |
| Stage names | English |
| Staff roll and the secret codes after it | English |
| Menus, fight screens, win and bonus screens | already English in the Japanese game, unchanged |

Tested in MesenCE (a Mesen 2 fork): every screen beside the original, and playthroughs of the normal game, the expert game up to
the last hidden stage and the VS game. Not tested on a real console. Start from power-on: savestates of the Japanese version show
garbled text.

Base ROM: `Gojira - Kaijuu Daikessen (Japan)` (No-Intro), 2,621,440 bytes, no copier header, CRC32 `29CE8E57`, MD5
`a8979138569ec2a9ecdba69334593ccc`, SHA-1 `65c9f398935ddf361680b8def278d35771b1e09c`. The patched ROM is 4,194,304 bytes; its
hashes are in the README of the patch.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with Pillow, [asar](https://github.com/RPGHacker/asar) 1.91 in `tools/asar/`, and your own dump of the
Japanese game.

```sh
git clone https://github.com/mtlgames/gojira-kaijuu-daikessen-en
cd gojira-kaijuu-daikessen-en
# copy your dump to: rom/Gojira - Kaijuu Daikessen (Japan).sfc
#   (2,621,440 bytes, SHA-1 65c9f398935ddf361680b8def278d35771b1e09c; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/gojira_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Toho's and is included only so the
translation can be checked against it. Godzilla and the game are (c) Toho; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
