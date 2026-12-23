"""Phase 8 check: smoke, every text shown, centred texts measured in the screenshots, nothing changed beside the texts, a current
verdict on every tour sheet.

    python -X utf8 tools/qa_check.py

Builds first. After a change to the build run tools/tour.py, review what `qa_gate.py todo` lists (docs/visual-qa-brief.md), then
this. The steps don't depend on each other, so they run at the same time. Exit 0 only when all pass.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatch
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
STILL = "work/qa/run/en/scenes"
# Centred texts: scenes, the inside of their boxes (x, y, w, h), how to tell the letters from the background.
CENTRED = (
    ("stage_*", ["72,182,112,14"], ["--ink", "239,239,239", "--diff", "20"]),
    ("card_*", ["40,115,176,20"], ["--ink", "255,255,255", "--diff", "60"]),
    ("splash_*", ["0,30,256,72", "0,160,256,70"], []),
    ("enemy_*", ["144,125,64,23"], []),
    ("vs_*", ["24,134,64,24", "168,134,64,24"], []),
)
SKIP = {"enemy_gotengo", "vs_won", "vs_bonus"}  # the game leaves this plate empty; two fight screens

# Where a screen may differ from the original's at the same frame, x, y, w, h: its text, and what blinks or flickers there (the
# English build can be a frame ahead). First match counts; no match = not a pixel; None = the whole background moves.
ROSTER = (64, 176, 128, 48)  # static noise on beaten monsters
ICONS = [(8, 180, 32, 28), (216, 180, 40, 28)]
MAY_DIFFER = (
    ("flow_moves_*", [(280, 84, 232, 256)]), ("moves_*", [(280, 84, 232, 256)]),
    ("enemy_gotengo", [(144, 56, 64, 93), ROSTER]), ("enemy_*", [(144, 124, 64, 25), ROSTER]),
    ("card_*", [(56, 112, 144, 24), ROSTER]), ("splash_*", [(0, 30, 256, 72), (0, 160, 256, 66)]),
    ("title", [(0, 16, 256, 124)]), ("menu", [(0, 16, 256, 124)]), ("setup", [(0, 16, 256, 124)]),
    ("won", [(8, 31, 104, 2), *ICONS]), ("lost", [(8, 31, 104, 2), *ICONS]), ("bonus", ICONS),
    ("vs_won", []), ("vs_bonus", []), ("vs_*", None), ("stage_*", None),
)
WHITE_TEXT = ("staff_*", "code_*")  # text all over the page: only the monster is compared


def beside_the_text(shot):
    """The box of what differs from the original's shot where it shouldn't, or None."""
    name = shot.parent.name if shot.parent.name.startswith("flow_") else shot.stem
    twin = ROOT / "work/qa/run/jp" / shot.relative_to(ROOT / "work/qa/run/en")
    ours, theirs = (Image.open(p).convert("RGB") for p in (shot, twin))
    if ours.size != theirs.size:
        return "size"
    if any(fnmatch(name, g) for g in WHITE_TEXT):
        # keep a dot only where one of the two is coloured
        mask = ImageChops.lighter(*(i.convert("HSV").getchannel("S") for i in (ours, theirs))).point(lambda s: 255 * (s > 90))
        ours, theirs = (Image.composite(i, Image.new("RGB", i.size), mask) for i in (ours, theirs))
    else:
        boxes = next((b for g, b in MAY_DIFFER if fnmatch(name, g)), [])
        for x, y, w, h in boxes or []:
            for i in (ours, theirs):
                i.paste(0, (x, y, x + w, y + h))
        if boxes is None:
            return None
    # Fades run in steps of 8 or 9, and may be a step ahead. Threshold each channel: grey would hide a strong blue.
    return ImageChops.difference(ours, theirs).point(lambda v: 255 * (v > 18)).getbbox()


def steps():
    yield [f"{SCRIPTS}/emu.py", "build/gojira_en.sfc", "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt", "--smoke"]
    yield [f"{SCRIPTS}/textcover.py", "work/qa/run/en", "build/strings.tsv"]
    yield [f"{SCRIPTS}/qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"]
    for scenes, boxes, how in CENTRED:
        for shot in sorted((ROOT / STILL).glob(f"{scenes}.png")):
            if shot.stem not in SKIP:
                yield [f"{SCRIPTS}/inkbox.py", f"{STILL}/{shot.name}", *boxes, *how]


def main():
    if subprocess.run(PY + ["build.py"], cwd=ROOT).returncode:
        return 1

    def run(step):
        return step, subprocess.run(PY + step, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    centred = failed = 0
    with ThreadPoolExecutor(8) as ex:
        for step, r in ex.map(run, list(steps())):
            measured = "inkbox" in step[0]
            centred += measured
            failed += r.returncode != 0
            if r.returncode or not measured:
                print("$", Path(step[0]).name, *step[1:], f"(exit {r.returncode})")
                print((r.stdout + r.stderr).rstrip(), flush=True)
        shots = sorted((ROOT / STILL).glob("*.png"))
        moves = [s for flow in ("top", "bottom") for s in sorted((ROOT / f"work/qa/run/en/flow_moves_{flow}").glob("f0*.png"))]
        boxes = [None, *ex.map(beside_the_text, shots + moves), None]
        for shot, before, box, after in zip(shots + moves, boxes, boxes[1:], boxes[2:]):
            # In a flow a blink or a page change can fall on one shot; what is broken stays (0.5 s from shot to shot).
            if box and (shot in shots or box in (before, after)):
                failed += 1
                print(f"{shot.relative_to(ROOT).as_posix()}: differs from the original beside its text, at {box}")
    print(f"{len(shots)} screens and {len(moves)} frames of the move list compared with the original beside their text")
    failed += len(shots) < 109 or len(moves) < 200
    print(f"{centred} screens measured for centring")
    failed += centred < 50  # 10 stages, 11 cards, 11 splashes, 10 enemy plates, 11 VS plates: a missing tour is no pass
    print("phase 8:", "FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
