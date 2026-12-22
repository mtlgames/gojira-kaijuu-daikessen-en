# Gotchas for the skill (one line each: reference file, then the fact)

- emulator-qa.md §Hooks: `snes_romreads.lua` only watches `$8000-$FFFF` of each bank, so on HiROM it misses reads from the lower half of `$C0-$FF`, and it logs each PC once per bank; `tools/re/romreads.lua` here covers the whole bank and logs per 256-byte page.
- emulator-qa.md §Hooks: `emu.setState({["cpu.pc"] = x})` inside an `L.on_exec` callback works in Mesen: it jumps to a screen routine no variable reaches.
- platform-snes.md: static disassembly misses code started as a task by a call with an inline 24-bit address (`JSL spawn : dl routine`); log executed PCs with their M/X flags and feed them to the tracer.
- platform-snes.md: a Mode 7 screen can use a fixed tile set of all 256 2x2 patterns of 4 colours, so its tilemap is a 2bpp picture and any text can be redrawn with no font or tile limit.
- platform-snes.md: text on a BG mode 5 screen is 512 dots wide: a 16-dot cell looks half width in a 256-wide shot.
- SKILL.md §TSV edits: the Edit tool also strips a trailing space at the end of a `.tbl` line (`01= `): name the space `<sp>`.
