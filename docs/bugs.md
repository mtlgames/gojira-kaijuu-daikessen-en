# Bugs

What playtests and players report. `- [ ]` open, `- [x]` fixed or ruled, with the build or the reason. How to playtest:
`docs/playtester-brief.md`. Sessions (shots, states, presses) are in `work/playtest/`.

## Playtest of the release candidate, 2026-12-23

ROM SHA-1 `97eb2322fa786facf3afceb6c4bd5a7b927fd9d9` (the v1.0 build). Four agent playtesters, each from a cold boot. **No issues.**

| Session | Played | Cheats |
|---|---|---|
| `normal` | normal level, Godzilla: all 8 stages, ending, staff roll, back to the title | full health, fights win themselves |
| `expert` | expert, all eight move lists read; Mothra: all 9 stages with Super Mechagodzilla and the Gotengo, ending, staff roll | the same |
| `vs`, `vs2` | VS set-up, all name plates and stage names, a match; the secret code, then the Gotengo and Super Mechagodzilla, Tokyo Bay | L stands in for player 2's A |
| `nocheat` | practice level, King Ghidorah: a stage won, a match lost, continue, game over, attract mode | none |

Looked odd to a player, but not a translation bug:

- [x] Gotengo on the name plate, Atragon on the VS splash: D10
- [x] The outlined names on the VS splash run past the screen while they zoom in: the game's own effect, the final names fit
- [x] Godzilla's tail touches a letter of "Advertising" on the staff roll: it touches the original's text at the same spot
- [x] In Tokyo Bay the Gotengo starts under water and hits nothing until Up is pressed: it starts there in the original too, and the build changes no fight code
- [x] Pause shows no text, and the last staff page waits for start: the build changes no code there (`tests/test_writes.py`)

Not covered: a match between two human players (the headless emulator has no second pad), a VS round ended by time, the end of a
VS match with the Gotengo. Both secret characters on one VS splash: the `splash_supermecha` scene, checked in phase 8.
