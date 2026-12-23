# Visual-QA reviewer brief - Gojira: Kaijuu Daikessen

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- `glossary.md`. The original's screens are on the sheets themselves (right half of each pair); single shots of both ROMs are in
  `work/qa/run/en/` and `work/qa/run/jp/`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, look at the original beside it. If it shows the same thing, it is the game's own behaviour:
  `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
Every picture on a sheet is a pair: the English build on the left, the original Japanese game on the right, same screen, same
frame. Japanese in the right half of a pair is expected. Compare each pair: place, centring, colours, leftovers.

An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok` (the controller adds the game's own below):
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original's sheet.
- the title is redrawn on purpose as GODZILLA / DESTROY ALL MONSTERS (the announced US name), and 海底軍艦 on the VS splash as
  ATRAGON (that film's English title) while the plate of the same ship says GOTENGO;
- `flow/` sheets are pairs from one run, in order: random fights, blinking cursors and typing may be a few
  frames apart. Judge the text and the picture, not the timing. A black JP tile = no frame of the original at that point;
- menus, HUD, STAGE n, results, PUSH START BUTTON! and the headings of the select screens were English in the original;
- blink phases: the 1P/2P brackets (blue or orange), the monster icons in the fight's corners and the health bars may show another
  colour than in JP (measured: each English frame equals the original's a frame or two later);
- the magenta mark on the map of Japan (ENEMY'S DATA) is 4 dots high and the same for every monster: decoration, not text;
- on the stage card the round map marker may lie under the stage name or STAGE n, as it does under STAGE 2 in the original;
- KING GHIDORAH and MECHAGODZILLA fill their plates up to 1 or 2 dots from the edge: measured, nothing is cut;
- the Gotengo's name plate and portrait are empty on the enemy select, in the original too;
- `flow/fade_*` show zooms and fades on purpose: outlines, cut-off letters and dim text there are the animation if JP does the same.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
