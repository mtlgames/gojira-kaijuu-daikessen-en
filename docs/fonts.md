# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/moves.txt | drawn for this project | same as the repo (LICENSE) | yes | move list on PLAYERS MONSTER SELECT, any letter width, hi-res dots | - |
| fonts/tiny.txt | drawn for this project | same as the repo (LICENSE) | yes | name plates (capitals, 5 dots high), marker build | - |
| fonts/plate.txt, plate_narrow.txt | drawn for this project | same as the repo (LICENSE) | yes | monster names on the plates, 10 dots high | - |
| fonts/stage.txt | drawn for this project | same as the repo (LICENSE) | yes | stage names | - |
| fonts/slab.txt | drawn for this project (polygons) | same as the repo (LICENSE) | yes | title logo; VS splash: Godzilla, Anguirus, King Ghidorah, Megalon, all Mechagodzillas | - |
| fonts/staff.txt | DotGothic16, https://github.com/google/fonts/tree/main/ofl/dotgothic16 | OFL 1.1, fonts/ofl/DotGothic16-OFL.txt | yes | staff roll | its ASCII letters at 16 pixels as a glyph sheet, cut to their ink (tools/re/ttf2txt.py); stays under the OFL |
| fonts/ofl/Shojumaru-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/shojumaru | OFL 1.1, Shojumaru-OFL.txt | yes | VS splash: Gigan | - |
| fonts/ofl/TradeWinds-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/tradewinds | OFL 1.1, TradeWinds-OFL.txt | yes | VS splash: Biollante | - |
| fonts/ofl/ChangaOne-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/changaone | OFL 1.1, ChangaOne-OFL.txt | yes | VS splash: Mothra | - |
| fonts/ofl/BlackOpsOne-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/blackopsone | OFL 1.1, BlackOpsOne-OFL.txt | yes | VS splash: Atragon | - |
