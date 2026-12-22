"""Phase 2 check and state library: every scene of scenes.tsv from a cold boot, proven, with a state and a proof shot.

    python -X utf8 tools/debug/regen.py [SCENE ..] [--rom build/gojira_en.sfc] [--out work/states] [--jobs 6]

Builds first (with the default --rom), then runs the skill's scene_states.py regen with tools/debug/warp.lua: states and
shots land in OUT/<scene>.mss / .png. Names (or globs: "card_*") limit the run. Then it checks the scene list itself: each
resource with Japanese in it (JAPANESE, from docs/re/graphics.md) must be proven loaded by a scene that passed.
Exit 0 only when all of it holds. A plain `python` command, so cmd.exe, PowerShell and sh run it alike.
"""
import argparse
import fnmatch
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
SCENES = ROOT / "tools" / "debug" / "scenes.tsv"
JAPANESE = {2, 7, 19, *range(27, 38), *range(46, 57), *range(67, 78)}


def rows():
    lines = SCENES.read_text(encoding="utf-8").splitlines()
    return [ln for ln in lines if ln.strip() and not ln.startswith("#")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--rom")
    ap.add_argument("--out", default="work/states")
    ap.add_argument("--jobs", type=int, default=10, help="emu.py's machine-wide slots still cap what really runs")
    a = ap.parse_args()
    if not a.rom and subprocess.run(PY + ["build.py"], cwd=ROOT).returncode:
        return 1
    picked = [r for r in rows() if not a.scenes or any(fnmatch.fnmatch(r.split("\t")[0], s) for s in a.scenes)]
    if not picked:
        sys.exit("no such scene")
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "scenes.tsv"
        listing.write_text("\n".join(picked) + "\n", encoding="utf-8")
        code = subprocess.run(PY + [str(Path(SCRIPTS) / "scene_states.py"), "regen", str(listing),
                                    "--rom", a.rom or "build/gojira_en.sfc", "--warp", "tools/debug/warp.lua",
                                    "--out", a.out, "--jobs", str(a.jobs), "--frames", "2600"], cwd=ROOT).returncode
    proven = set()
    for row in picked:
        log = ROOT / a.out / "_run" / row.split("\t")[0] / "log.txt"
        for line in log.read_text(encoding="utf-8").splitlines() if log.exists() else []:
            if line.startswith("PROVEN"):
                proven |= {int(n) for n in line.split()[1:]}
    if not a.scenes and JAPANESE - proven:
        print("no scene proves these Japanese resources:", sorted(JAPANESE - proven))
        code = code or 1
    print(f"{len(picked)} scenes:", "FAILED" if code else "OK")
    return code


if __name__ == "__main__":
    sys.exit(main())
