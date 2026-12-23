"""Bytes sent to VRAM and co. in each frame, from a run with the skill's snes_dmalog.lua: is a frame's vblank too full?

    python -X utf8 tools/re/dmaframes.py RUNDIR/log.txt [FIRST LAST | SOURCE]

SOURCE: the start of a 24-bit address ("E9"): only the frames around the first and the last DMA from there.
For comparison: the original itself sends up to 7200 bytes in a frame when the move list changes page.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(r"f(\d+) pc=\w+ ch\d src=(\w+) n=(\w+) bbus=(\w+) vram=(\w+)")


def main():
    log, *span = sys.argv[1:]
    frames = defaultdict(list)
    for m in filter(None, map(LINE.match, Path(log).read_text(encoding="utf-8").splitlines())):
        frames[int(m[1])].append(m.groups()[1:])
    if len(span) == 1:
        hits = [f for f, dmas in frames.items() if any(d[0].startswith(span[0]) for d in dmas)]
        first, last = min(hits) - 6, max(hits) + 6
    else:
        first, last = map(int, span or (0, 1 << 30))
    for f in sorted(frames):
        if first <= f <= last:
            print(f, sum(int(n, 16) or 0x10000 for _, n, _, _ in frames[f]),
                  " ".join(f"{src}+{n}>{bus}:{vram}" for src, n, bus, vram in frames[f]))


if __name__ == "__main__":
    main()
