"""Build the English ROM: build/gojira_en.sfc from rom/Gojira - Kaijuu Daikessen (Japan).sfc.

    python -X utf8 build.py

Checks the dump against rom.sha1 first. Phase 0: the output is still the unmodified game.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402

SRC = ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc"
OUT = ROOT / "build" / "gojira_en.sfc"


def build(out=OUT):
    check_rom.check()
    rom = SRC.read_bytes()
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.read_bytes() != rom:  # the same ROM keeps its time: QA sheets are dated against it
        out.write_bytes(rom)
    return out


if __name__ == "__main__":
    print("built", build().relative_to(ROOT).as_posix())
