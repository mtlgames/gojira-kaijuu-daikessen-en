# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers for unattended runs, given with the project on 2026-12-23.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first) |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | The skill's default: full names and terms; engine work before shortening |
| D5 | 2026-12-23 | Text drawn as graphics | all in scope (default), list what stays | Translate all of it (titles, menus, banners, cards); leave the original Japanese logo only if it has no official English version |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint. Never publish a release or change the repo's visibility; the run ends at a built and verified release zip |
| D7 | 2026-12-23 | Existing saves, memory cards or savestates | - | None provided; build the debug tool as usual |
| D8 | 2026-12-23 | Review agent where no subagent is used | agent:model:effort | `claude:claude-opus-5-6:high` (set by the harness; it wins over this file) |
| D9 | 2026-12-23 | Title logo (applies D5; agent's reading, not asked) | keep the Japanese logo; "Godzilla: Destroy All Monsters"; "Godzilla: The Great Battle of the Monsters" | Redraw as GODZILLA / DESTROY ALL MONSTERS in the original's lettering and colours: Toho announced this game for the US under that name (Nintendo Power, May 1995, p. 103). No English logo art was found, so the lettering is ours |
| D10 | 2026-12-23 | 海底軍艦 on the VS splash (applies D2; agent's reading, not asked) | "Atragon"; "Undersea Warship"; "Gotengo" as on the plate | Atragon: the splash shows film titles in their poster lettering, and this is that film's English title |
| D11 | 2026-12-23 | Staff names (applies D2, D3) | Hepburn guesses; Wikizilla's English transcript of these credits | Wikizilla's readings, as kanji names can be read several ways. One heading differs: the picture says アドバタイザー (advertiser), so "Advertising", not "Advisor" |
| D12 | 2026-12-23 | Move names (no official list) | Toho Kingdom's fan names as they are; reworded | Toho Kingdom's, reworded where stiff ("Revolving"), and one word per Japanese term: 百烈 = Hundred-Hit, 急降下 = Dive, 体当り = Slam |
| D13 | 2026-12-24 | Publishing v1.0 (lifts D6 for this release only) | - | After a human QA session with no reports the user said "all good", publish, then clean up. Told that the title reads GODZILLA / DESTROY ALL MONSTERS, they didn't ask for the Japanese logo, so D9 stands |
