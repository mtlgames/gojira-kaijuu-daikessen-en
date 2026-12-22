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

Pads: `$051A/B` held, `$0522/3` newly pressed (player 1), `$0524/5` (player 2); A = bit 7 of `$0523` (guess for player 2).

## Forcing a screen
`tools/debug/force.lua` (usage in its header) from a state on the title menu: press Start with `FORCE=[[0EA2=3 0EA3=2 0EAC=9]]` for the
ending, `[[0EA2=1 0EA4=1 0EA3=1 0EAC=0]]` for the enemy select, `[[0EA2=2]]` for VS, `[[0EA2=1 053B=2]]` with `GOTO=0x809F` for
continue. Phase 2 turns this into the scene list.

## The game's own codes (Toho Kingdom, not tried yet)
On the main menu, hold L+R: Y X A B = Super Mechagodzilla in VS; Up Left Right Down Y X B A = Gotengo and Tokyo Bay in VS. Holding
Select on player 2's monster choice makes the computer play it: useful for reaching VS fights with one pad.
