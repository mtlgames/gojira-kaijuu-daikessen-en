# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started (phase 0, setup, passed 2026-12-23). The build is still the unmodified game.
- **Done:** repo wired (hooks, `rom.sha1`, tools), emulator self-check (boot, input, Lua), `tools/routes/boot.txt` goes from a
  cold boot through the title and mode select to the monster select.
- **Next:** phase 1 (SKILL.md table). Seen so far, not yet studied:
  - Header: HiROM + FastROM, 2.5 MiB, no SRAM, title `ｺﾞｼﾞﾗ ｶｲｼﾞｭｳﾀﾞｲｹｯｾﾝ`.
  - Title logo ゴジラ 怪獣大決戦 is a graphic; "PUSH START BUTTON!", NORMAL GAME / VS GAME / SET UP are already English.
  - Monster select: name plate (怪獣王 / ゴジラ) looks like a graphic; the move list (放射火炎, ハイパー放射熱線, ハンマーフック)
    types itself out in a narrow 8x16-looking font, so that is probably tile text.
  - Research question: is there an official English title or logo (D5), and an earlier fan patch (D2)?
- **Open bugs:** none.
- **Waiting on the user:** nothing.
