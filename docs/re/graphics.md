# Graphics text survey

How it was made: every resource unpacked and looked at (`tools/lz.py dump`, `tools/re/resmontage.py`, `contmontage.py`,
`tools/m7pic.py`), every raw bank from `$D1:0000` up swept as tiles (monster sprites only), plus a tour of boot, title, set-up,
attract mode, both select screens, stage card, VS splash, fight, continue, game over, ending and staff roll. Resource ids
per screen come from `tools/re/reslog.lua`. Every row but 163 has been seen in its screen: `tools/debug/regen.py` reaches each one
from a cold boot (scene names: `tools/debug/scenes.tsv`). The screens after a fight (STAGE n CLEAR, GODZILLA WIN, DOUBLE K.O.,
TIME OVER, BONUS POINT) are all English.

## Japanese to redraw

Every text below, line by line, is in `script/pictures.json` (staff names included, read from the pictures at 4x).

| Resource | Text | Screen | Format |
|---|---|---|---|
| 2 | ゴジラ 怪獣大決戦 (title logo) | title; dimmed behind SET UP | container: `$1FE0` bytes of tiles + map + palette |
| 7 | move list font (kanji/kana cells) | player monster select | 4bpp tiles; text itself in [text.md](text.md) |
| 19 | ランダム, 大阪城周辺, 富士五湖, 世界子供ランド, 東京近郊, 横須賀, 若狭湾, みなとみらい21, 幕張ベイエリア, 東京湾 | stage card over the map (STAGE n + name), VS SET UP screen | container; one name per 2 map rows, up to 14 cells; STAGE and digits already English |
| 27 | ゴジラ | VS splash | quadrant picture 256 x 64 |
| 28 | アンギラス | " | " |
| 29 | キングギドラ | " | " |
| 30 | ガイガン | " | " |
| 31 | メガロ | " | " |
| 32 | メカゴジラ (1974 lettering) | " | " |
| 33 | ビオランテ | " | " |
| 34 | モスラ | " | " |
| 35 | メカゴジラ (1993 lettering) | " | " |
| 36 | スーパーメカゴジラ | " | " |
| 37 | 海底軍艦 | " | " |
| 46 | ゴジラ 怪獣大決戦 / STAFF | staff roll | quadrant picture 256 x 224 |
| 47-54 | staff roles and names | " | " |
| 55 | 制作・販売 TOHO CO., LTD. / 開発 Alfa System / タイトル画面で、LR+Y・X・A・B | last page, Super Mechagodzilla code | " |
| 56 | the same with LR+↑・←・→・↓・Y・X・B・A | last page, Gotengo code | " |
| 67 | 怪獣王 / ゴジラ | name plate: player select, enemy select, VS select | 24 tiles, 64 x 24 dots, own palette |
| 68 | 暴竜 / アンギラス | " | " |
| 69 | 宇宙超怪獣 / キングギドラ | " | " |
| 70 | サイボーグ怪獣 / ガイガン | " | " |
| 71 | 昆虫怪獣 / メガロ | " | " |
| 72 | ロボット怪獣 / メカゴジラ | " | " |
| 73 | バイオ怪獣 / ビオランテ | " | " |
| 74 | 巨大蛾怪獣 / モスラ | " | " |
| 75 | Gフォース対ゴジラ兵器 / メカゴジラ | enemy select (stage 8), VS select | " |
| 76 | Gフォース対ゴジラ兵器 / スーパーメカゴジラ | enemy select (stage 8, expert), VS select | " |
| 77 | 万能戦艦 / 轟天号 | VS select only (blank on the enemy select, stage 9) | " |
| 163 | 飛びもの ("projectile") | placeholder tiles loaded for Anguirus, who has no projectile; never seen drawn (guess) | 24 tiles |

The plates on the player select are the same 24 tiles doubled in width for mode 5 (`$C0:1663`, guess from the code), so the
hi-res screen gives them no extra detail.

## Already English
0 TOHO CO., LTD. PRESENTS, 1 Alfa System, 3 copyright, 4 SELECT STEREO/MONO, 8 ENEMY/PLAYER, 11 PLAYERS/ENEMY MONSTER SELECT,
16 ENEMY'S DATA, 22 1P/2P, 24 PLAYER 1/2 VS, 26 menu and SET UP, 38 VS, 40 PUSH START BUTTON! CONTINUE and digits, 42 GAME OVER,
113 fight HUD (time, WIN, TOTAL, PERFECT, RANK, STAGE, BATTLE, BONUS, HI-SCORE, FIGHT). Backgrounds 143-151 have no signs.
