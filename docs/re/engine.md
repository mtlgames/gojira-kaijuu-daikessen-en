# Engine: main loop, modes, screens

Code is in banks `$C0` and `$C1`. `python -X utf8 tools/re/trace65816.py --exec <exec.txt> ..` writes the annotated listing
(`work/dis/trace.txt`; run `tools/re/execlog.lua` first, static tracing alone misses code started as tasks); `tools/re/show.py
C0808B C081CE` prints a slice.

## Main loop `$C0:808B-819B` (verified: forcing the variables at `$C0:8110` reaches each screen)

| Address | What |
|---|---|
| `$0EA2` | mode: 0 title/attract, 1 normal game, 2 VS game, 3 ending |
| `$0EA3` | game level: 0 practice, 1 normal, 2 expert |
| `$0EA4` | 0 = player monster not chosen yet (runs `$C0:0939`) |
| `$0EAC` | stage counter: 8 and 9 end the game (9 always; 8 unless level = 2 and bit 0 of `$0EA1` is set, the Gotengo stage) |
| `$0566` / `$0568` | player 1 / 2 character: 0 Godzilla, 1 Anguirus, 2 King Ghidorah, 3 Gigan, 4 Megalon, 5 Mechagodzilla (1974), 6 Biollante, 7 Mothra, 8 Mechagodzilla (1993), 9 Super Mechagodzilla, 10 Gotengo |
| `$053B` | fight result; 2 = the player lost, goes to continue |
| `$0EB0` | cursor on the select screens |

| Routine | Screen |
|---|---|
| `$C0:495F` | title, menu, set-up |
| `$C0:0939` | PLAYERS MONSTER SELECT |
| `$C0:16C3` | ENEMY MONSTER SELECT and the stage card |
| `$C0:1F54` | VS game select |
| `$C0:5780` | VS splash; character id -> resource through `$C0:5C41` |
| `$C0:5D3D` | continue, game over |
| `$C0:5F6D` | ending picture, staff roll, last page. `$1DC4` = 9 or `$0A` (last enemy) picks the page with a code (guess) |

Tasks: `JSL $C0:FB95` starts the routine whose 24-bit address follows the call inline; `$C0:FC57` waits a frame, `$C0:FC4E`
waits A frames, `JML $C0:FCDF` ends a task. The inline bytes disassemble as junk.

Pads: `$051A/B` held, `$0522/3` newly pressed (player 1), `$0524/5` (player 2); A = bit 7 of `$0523` / `$0525` (verified for both).

## Forcing a screen (verified: all 109 scenes)
`tools/debug/warp.lua` holds the scene list; `python -X utf8 tools/debug/regen.py` proves it. The hook sits at `$C0:80DA` (before the
logos), writes the variables and moves the PC: `$8110` mode dispatch, `$8155` normal fight (splash first), `$8180` VS fight, `$8108`
attract fight, `$809F` after a lost fight.

More variables, all used by the warps:

| Address | What |
|---|---|
| `$0EAD` | bit per beaten enemy; `FF` starts the last-enemy scene. Stage 8 is Super Mechagodzilla on expert (or with bit 1 of `$0EA1`), Mechagodzilla (1993) below that |
| `$0542` | fight stage 0-8. In resource 19 the name row is stage + 1 (row 0 = random) |
| `$0EA7` / `$0EA9` / `$0EAA` | VS cursors: player 1, player 2, stage (0 = random). `$1CDC` / `$1CDE` are the live copies on the select screen |
| `$0EAE` | secret codes entered: bit 0 Gotengo and Tokyo Bay, bit 1 Super Mechagodzilla. A cursor on a locked character hangs the game |
| `$1CE0` | VS select step: bits 1 and 2 = players ready, `0F` = set-up, `FF` = start |
| `$0541` | 1 while a round is being fought |
| `$05E8` / `$05EA` | health of player 1 / 2 (16 bit); `$053D` time (16 bit) |
| `$0539` | round result: 1 player 1 won, 2 lost, 3 draw; bit 7 = time over |
| `$0564` / `$0565` | rounds won |
| `$1DBC` | staff page 0-9 (cleared at `$C0:63B1`); page 9 shows its code line 8 seconds after the names |

## The game's own codes (Toho Kingdom; the button lists at `$C0:4BFB` match)
On the title screen, before start is pressed (on the main menu they don't take; verified by a playtest), hold L+R: Y X A B = Super Mechagodzilla in VS; Up Left Right Down Y X B A = Gotengo and Tokyo Bay in VS too
(it sets both bits). Holding Select on player 2's monster choice makes the computer play it.
