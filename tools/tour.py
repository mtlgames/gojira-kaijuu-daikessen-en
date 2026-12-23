"""QA tour (phase 8): every screen of the build from a cold boot, beside the original's, as sheets for the reviewers.

    python -X utf8 tools/tour.py            build, run what changed, make the sheets, list them in work/qa/manifest.tsv

Runs, each a cold boot, for the English ROM and the original:
- all scenes of tools/debug/scenes.tsv (tools/debug/regen.py): work/qa/run/<en|jp>/scenes/<scene>.png
- the FLOWS below, shot every few frames: work/qa/run/<en|jp>/<flow>/. In English they log which move texts the game read
  (the skill's textcover.lua), for tools/qa_check.py.
Sheets: work/qa/tour/**.png, each picture as a pair: English left, the original right, at the same frame:
- still/<scene>   the whole screen, 1024 dots wide
- zoom/<name>     the text of several scenes, cut out and enlarged (ZOOMS)
- flow/<name>_<n> what happens between the scenes (SHEETS)
A run is skipped when its ROM and the warp files are those of its last good run.
"""
import argparse
import glob
import hashlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

sys.path.append(str(SCRIPTS))
import pool  # noqa: E402
import sheet  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
QA = ROOT / "work" / "qa"
BUILT = ROOT / "build" / "gojira_en.sfc"
ROMS = {"en": BUILT, "jp": ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc"}
OUT = QA / "tour"
WARP, SCENES = ROOT / "tools" / "debug" / "warp.lua", ROOT / "tools" / "debug" / "scenes.tsv"

NAMES = [ln.split("\t")[0] for ln in SCENES.read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
# run: (scene of warp.lua, a shot every n frames)
FLOWS = {
    "flow_boot": ("flow_boot", 30), "flow_moves_top": ("flow_moves_top", 30), "flow_moves_bottom": ("flow_moves_bottom", 30),
    "flow_select": ("flow_select", 15), "flow_vs": ("flow_vs", 30), "flow_won": ("flow_won", 30),
    "flow_continue": ("flow_continue", 30), "flow_vs_won": ("flow_vs_won", 30), "flow_ending": ("flow_ending", 30),
    # fades and zooms, shot closely
    "fade_title": ("title", 6), "fade_card": ("card_gigan", 6), "fade_splash": ("splash_supermecha", 6),
    "fade_moves": ("moves_mechagodzilla", 6),
}
LIST = (272, 84, 240, 256)  # name plate and move list on the 512-dot player select
# sheet: (run, first frame, last frame, cut, how much of the picture must have changed for another tile)
SHEETS = {
    "boot_1": ("flow_boot", 0, 2700, None, 0.03), "boot_2": ("flow_boot", 4500, 99999, None, 0.03),
    "moves_top": ("flow_moves_top", 0, 99999, LIST, 0.012), "moves_bottom": ("flow_moves_bottom", 0, 99999, LIST, 0.012),
    "moves_flick": ("flow_select", 390, 2030, LIST, 0.004), "select": ("flow_select", 2030, 3560, None, 0.02),
    "vs": ("flow_vs", 380, 99999, None, 0.004), "won": ("flow_won", 1200, 99999, None, 0.03),
    "continue": ("flow_continue", 0, 99999, None, 0.02), "vs_won": ("flow_vs_won", 900, 99999, None, 0.03),
    "ending": ("flow_ending", 1500, 99999, None, 0.01),
    "fade_title": ("fade_title", 600, 99999, None, 0.02), "fade_card": ("fade_card", 700, 99999, None, 0.02),
    "fade_splash": ("fade_splash", 100, 99999, None, 0.02), "fade_moves": ("fade_moves", 390, 1000, LIST, 0.004),
}
# sheet: (scenes, cut, enlarged by, columns)
ZOOMS = {
    "enemy_plates": ("enemy_", (136, 116, 80, 40), 4, 3), "vs_plates": ("vs_", (16, 128, 224, 36), 2, 2),
    "stage_names": ("stage_", (56, 158, 144, 44), 3, 2), "card_names": ("card_", (56, 84, 144, 56), 3, 2),
    "move_lists": ("moves_", LIST, 2, 2),
}


def run_key(lang, *flow):
    """What a run depends on. Warps to a scene don't use the flows in warp.lua."""
    warp = WARP.read_text(encoding="utf-8")
    if not flow or not flow[0].startswith("flow_"):
        warp = warp[:warp.index("-- Flows:")] + warp[warp.index("-- Driver"):]
    digest = hashlib.sha1("|".join(map(str, flow)).encode() + warp.encode() + ROMS[lang].read_bytes())
    return hashlib.sha1(digest.digest() + SCENES.read_bytes()).hexdigest()


def run_scenes(lang):
    out, key = QA / "run" / lang / "scenes", run_key(lang)
    if pool.current(out / "done", key):
        return f"{lang} scenes: unchanged"
    code = pool.run_cmd(PY + ["tools/debug/regen.py", "--rom", str(ROMS[lang]), "--out", str(out)], out.with_suffix(".log"), 900)
    if code:
        return f"{lang} scenes: FAILED, see {out.with_suffix('.log')}"
    pool.mark(out / "done", key)
    return f"{lang} scenes: ok"


def run_flow(job):
    lang, flow = job
    scene, every = FLOWS[flow]
    out = QA / "run" / lang / flow
    key = run_key(lang, scene, every)
    if pool.current(out / "done", key):
        return f"{lang} {flow}: unchanged"
    shutil.rmtree(out, ignore_errors=True)  # shots of an older run would end up in the sheets
    out.mkdir(parents=True)
    cmd = PY + [f"{SCRIPTS}/emu.py", str(ROMS[lang]), "--out", str(out), "--script", str(WARP), "--var", f"SCENE='{scene}'",
                "--var", "STOP=1", "--frames", "15000", "--shot-every", str(every)]
    if lang == "en" and flow.startswith("flow_moves"):
        shutil.copy(BUILT.parent / "strings.tsv", out)
        cmd += ["--script", f"{SCRIPTS}/lua/probes/textcover.lua", "--var", "RANGES='E82800-E83FFF'"]
    code = pool.run_cmd(cmd, out / "emu.txt", 400)
    if code or "SCENE_OK" not in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
        return f"{lang} {flow}: FAILED (exit {code}), see {out}"
    pool.mark(out / "done", key)
    return f"{lang} {flow}: ok"


def view(path, cut, scale=1):
    """A shot as sheet.py's image; the 512-dot screens are cut or, as a tile among 256-dot ones, halved."""
    img = sheet.read_png(path)
    if cut:
        return sheet.zoom(sheet.crop(img, *cut), scale) if cut != LIST or img[0] == 512 else None
    return sheet.fit(img, 256, 239)


def diff(a, b):
    """sheet.diff for two RGB images of one size, fast where whole rows are the same (most are, from shot to shot)."""
    changed = sum(p[x:x + 3] != q[x:x + 3] for p, q in zip(a[3], b[3]) if p != q for x in range(0, len(p), 3))
    return changed / (a[0] * a[1])


def write(name, tiles, cols, per):
    """tiles: [(English image, original image or None)] -> pages of `per` pairs. vqa.py's own --jp pairs come out at half
    size on sheets this wide, so the pairs are made here."""
    for n in range(0, len(tiles), per):
        pairs = [sheet.side(en, jp or (*en[:2], 3, [bytes(en[0] * 3)] * en[1])) for en, jp in tiles[n:n + per]]
        out = OUT / f"{name}_{n // per + 1}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.sheet(pairs, cols, str(out))


def still(name):
    pair = [sheet.read_png(QA / "run" / lang / "scenes" / f"{name}.png") for lang in ("en", "jp")]
    w, h, _, rows = sheet.side(*(sheet.zoom(img, 512 // img[0]) for img in pair))
    sheet.write_png(OUT / "still" / f"{name}.png", w, h, rows)


def flow_sheet(name):
    run, first, last, cut, changed = SHEETS[name]
    tiles, before = [], None
    for path in sorted(glob.glob(str(QA / "run" / "en" / run / "f[0-9]*.png"))):
        if not first <= sheet.frame_no(path) <= last:
            continue
        img = view(path, cut)
        if img is None or sheet.is_blank(img) or (before and diff(before, img) <= changed):
            continue
        before = img
        twin = QA / "run" / "jp" / run / Path(path).name
        tiles.append((img, view(twin, cut) if twin.exists() else None))
    write(f"flow/{name}", tiles, *((4, 16) if cut else (3, 12)))
    return f"flow/{name}: {len(tiles)} tiles"


def zoom_sheet(name):
    prefix, cut, scale, cols = ZOOMS[name]
    shots = [f"{s}.png" for s in NAMES if s.startswith(prefix) and s not in ("vs_menu", "vs_won", "vs_bonus")]
    tiles = [tuple(sheet.zoom(sheet.crop(sheet.read_png(QA / "run" / lang / "scenes" / s), *cut), scale) for lang in ("en", "jp"))
             for s in shots]
    write(f"zoom/{name}", tiles, cols, 4 if cut == LIST else 12)
    return f"zoom/{name}: {len(tiles)} tiles"


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    began = time.time()
    if subprocess.run(PY + ["build.py"], cwd=ROOT).returncode:
        return 1
    (QA / "run" / "en").mkdir(parents=True, exist_ok=True)
    (QA / "run" / "jp").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as ex:  # emu.py's machine-wide slots cap what really runs
        jobs = [ex.submit(run_scenes, lang) for lang in ROMS]
        jobs += [ex.submit(run_flow, (lang, flow)) for flow in FLOWS for lang in ROMS]
        said = [j.result() for j in jobs]
    print(*said, sep="\n")
    if any("FAILED" in s for s in said):
        return 1
    print(f"runs: {time.time() - began:.0f} s", flush=True)
    shutil.rmtree(OUT, ignore_errors=True)  # all made from the runs just above
    (OUT / "still").mkdir(parents=True)
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(still, NAMES))
        for done in [*[ex.submit(flow_sheet, n) for n in SHEETS], *[ex.submit(zoom_sheet, n) for n in ZOOMS]]:
            print(done.result())
    print(f"sheets: {time.time() - began:.0f} s", flush=True)
    return subprocess.run(PY + [f"{SCRIPTS}/qa_gate.py", "init", "work/qa/manifest.tsv", "work/qa/tour", "--glob", "*.png",
                                "--build", str(BUILT.relative_to(ROOT))], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
