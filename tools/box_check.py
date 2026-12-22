"""Width gate: every text group has a box measured in-game with a shot (docs/boxes.tsv), and every move name fits its box.

    python -X utf8 tools/box_check.py [--shoot]

Writes work/boxes_text.tsv (all of script/, one line per string) and runs the skill's boxes.py on it, then draws the move
list the way the build does, which fails on a line that is too wide or a page with too many lines. Pictures can't outgrow
their box: tools/pictures.py only takes the original size.
--shoot first builds the marker ROMs (tools/markers.py), boots them cold to a scene for each box and saves the shots anew.
"""
import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import lz
import movefont
import resources
import script
from skill import SCRIPTS

ROOT = movefont.ROOT
PY = [sys.executable, "-X", "utf8"]
TEXT, BOXES, SHOTS = ROOT / "work" / "boxes_text.tsv", ROOT / "docs" / "boxes.tsv", ROOT / "work" / "qa" / "shots"
SCENES = ["moves_mechagodzilla", "moves_gigan", "title", "setup", "stage_7", "card_gigan", "splash_supermecha", "staff_2",
          "code_gotengo", "enemy_ghidorah", "vs_gigan"]


def shoot_rom(args, rom, scenes, prefix):
    for cmd in (["tools/markers.py", *args],
                ["tools/debug/regen.py", *scenes, "--rom", f"work/{rom}.sfc", "--out", f"work/{rom}"]):
        if subprocess.run(PY + cmd, cwd=ROOT).returncode:
            return 1
    for scene in scenes:
        shutil.copyfile(ROOT / "work" / rom / f"{scene}.png", SHOTS / f"{prefix}{scene}.png")
    return 0


def shoot():
    """Fails unless every scene is reached; whether each box shows its id is for a look at the shots."""
    SHOTS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor() as pool:
        return max(pool.map(shoot_rom, ([], ["--torture"]), ("markers", "torture"), (SCENES, SCENES[:1]), ("box_", "torture_")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shoot", action="store_true")
    code = shoot() if ap.parse_args().shoot else 0
    moves = script.load(script.MOVES)
    rows = ["\t".join((e["id"], e["box"], e["jp"], e["en"].replace("\n", "\\n")))
            for e in moves + script.load(script.PICTURES) if e["box"] != "placeholder"]  # resource 163 is never drawn
    TEXT.parent.mkdir(exist_ok=True)
    TEXT.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    code |= subprocess.run(PY + [f"{SCRIPTS}/boxes.py", str(TEXT), str(BOXES), "--root", str(ROOT)]).returncode
    rom = lz.ROM.read_bytes()
    try:
        movefont.layout(moves, resources.unpack(rom, *resources.extents(rom)[7])[1][1])
    except ValueError as err:
        print("move list:", err)
        code = 1
    print("width gate:", "FAILED" if code else "OK")
    return code


if __name__ == "__main__":
    sys.exit(main())
