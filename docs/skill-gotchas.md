# Gotchas for the skill (one line each: reference file, then the fact)

- emulator-qa.md §Hooks: `snes_romreads.lua` only watches `$8000-$FFFF` of each bank, so on HiROM it misses reads from the lower half of `$C0-$FF`, and it logs each PC once per bank; `tools/re/romreads.lua` here covers the whole bank and logs per 256-byte page.
- emulator-qa.md §Hooks: `emu.setState({["cpu.pc"] = x})` inside an `L.on_exec` callback works in Mesen: it jumps to a screen routine no variable reaches.
- platform-snes.md: static disassembly misses code started as a task by a call with an inline 24-bit address (`JSL spawn : dl routine`); log executed PCs with their M/X flags and feed them to the tracer.
- platform-snes.md: a Mode 7 screen can use a fixed tile set of all 256 2x2 patterns of 4 colours, so its tilemap is a 2bpp picture and any text can be redrawn with no font or tile limit.
- platform-snes.md: text on a BG mode 5 screen is 512 dots wide: a 16-dot cell looks half width in a 256-wide shot.
- emulator-qa.md §Debug tool: a warp that is a Lua coroutine (wait on RAM, press, idle) and ends with `L.stop()` needs no frame budget per scene; `scene_states.py` accepts it (the final shot and state still get written).
- emulator-qa.md §Debug tool: a RAM flag can hold while the screen is blank or mid-scroll (6 of 109 scenes here): also require the screen's own graphics resource to have loaded, and look at every proof shot once.
- emulator-qa.md §Hooks: headless Mesen has no pad in port 2 (`emu.setInput(.., 1)` does nothing): poke the game's own "newly pressed" byte from an exec hook where it is tested.
- pipeline.md §Identity build: an LZ packer that misses the original by a few bytes: walk the original's tokens beside your own greedy choice at the same position and count the misses by length, distance, previous token and run. That gave three rules here in a few minutes: no overlapping copies, a 256-byte cap, and two literals (no search at the second byte) for a 2-byte match at distance 65-256.
- pipeline.md §Identity build: blank the packed ranges (`FF`) before writing the blocks back, else a block the writer skips still compares equal.
- pipeline.md §Marker build: mark the pictures too, not just the strings: one tile sheet had two readers (a tilemap, and sprite lists with fixed tile numbers), and only the marker build showed that the second still drew Japanese.
- platform-snes.md §Engine patching: for a short fixed list, let the build draw each line proportionally and cut it into tiles, load them per page, and keep the game's typing routine: no runtime VWF, one small DMA hook, original timing.
- platform-snes.md: asar 1.91 prints a deprecation warning for `warnpc`; use `assert pc() <= $xxxxxx`.
- pipeline.md §Identity build: a pure-Python packer over the whole ROM took most of a minute per build: copy unedited resources as they are and let only the identity test pack everything again.
- SKILL.md §TSV edits: the Edit tool also strips a trailing space at the end of a `.tbl` line (`01= `): name the space `<sp>`.
