"""The dump (20 Mbit) and the built ROM (32 Mbit) carry a valid SNES header (HiROM + FastROM, no battery save)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

import build  # noqa: E402

pytestmark = pytest.mark.skipif(not build.SRC.exists(), reason="needs the original ROM in rom/")


def snes_checksum(rom):
    """20 Mbit = 16 Mbit + 4 Mbit; the smaller part is mirrored to the size of the larger one."""
    big, rest = rom[:0x200000], rom[0x200000:]
    return (sum(big) + sum(rest) * (len(big) // len(rest))) & 0xFFFF


def test_header(tmp_path):
    for rom, size in ((build.SRC.read_bytes(), 0x280000), (build.build(tmp_path / "out.sfc").read_bytes(), build.FULL)):
        assert len(rom) == size
        assert rom[0xFFD5:0xFFD9] == bytes((0x31, 0x00, 0x0C, 0x00))
        complement, checksum = (int.from_bytes(rom[a:a + 2], "little") for a in (0xFFDC, 0xFFDE))
        assert complement ^ checksum == 0xFFFF
        assert checksum == snes_checksum(rom)
