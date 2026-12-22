"""Flow-following 65816 disassembly of the original ROM: M/X widths are tracked through calls, PHP/PLP and branches.

    python -X utf8 tools/re/trace65816.py [--entry C0A8CF:mx ..] [--out work/dis/trace.txt]

Starts from the reset, NMI and IRQ vectors (plus every --entry; m/x lower case = 8-bit, M/X = 16-bit) and follows JSR,
JSL, JMP, branches and (abs,x) jump tables. Writes one line per instruction in address order, `; <- callers` above each
call target, and a summary. Code reached only through a RAM pointer needs an --entry.
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
import dis65816 as D  # noqa: E402

ROM = (ROOT / "rom" / "Gojira - Kaijuu Daikessen (Japan).sfc").read_bytes()
sys.setrecursionlimit(20000)


def off(a):
    return a & 0x3FFFFF


def is_code(a):
    bank, low = a >> 16, a & 0xFFFF
    if bank in (0x7E, 0x7F) or off(a) >= len(ROM):
        return False
    return bank >= 0xC0 or low >= 0x8000


def norm(a):
    """$80:8000 and $00:8000 are mirrors of $C0:8000."""
    bank = a >> 16
    return a if bank >= 0xC0 else (0xC00000 | (bank & 0x3F) << 16 | (a & 0xFFFF))


class Trace:
    def __init__(self):
        self.ins = {}  # addr -> (m8, x8, size, mnemonic, mode, value)
        self.callers = defaultdict(set)
        self.exits = {}  # (addr, m8, x8) -> flags at the first return
        self.conflicts = set()
        self.tables = {}
        self.unknown = set()

    def call(self, addr, m8, x8, src):
        addr = norm(addr)
        if src is not None:
            self.callers[addr].add(src)
        if not is_code(addr):
            return m8, x8
        key = (addr, m8, x8)
        if key in self.exits:
            return self.exits[key] or (m8, x8)
        self.exits[key] = None  # recursion: assume unchanged
        self.exits[key] = self.walk(addr, m8, x8) or (m8, x8)
        return self.exits[key]

    def walk(self, addr, m8, x8):
        todo, seen, result = [(addr, m8, x8, ())], set(), None
        while todo:
            addr, m8, x8, stack = todo.pop()
            while True:
                if addr in seen or not is_code(addr):
                    break
                seen.add(addr)
                old = self.ins.get(addr)
                if old and old[:2] != (m8, x8):
                    self.conflicts.add(addr)
                pc = off(addr)
                mn, mode = D.OPS[ROM[pc]]
                if mode in ("immM", "immX"):
                    size = 2 if (m8 if mode == "immM" else x8) else 3
                else:
                    size = D.SIZE.get(mode, 2)
                val = int.from_bytes(ROM[pc + 1:pc + size], "little")
                if not old:
                    self.ins[addr] = (m8, x8, size, mn, mode, val)
                bank = addr & 0xFF0000
                nxt = bank | ((addr + size) & 0xFFFF)
                if mn == "REP":
                    m8, x8 = m8 and not val & 0x20, x8 and not val & 0x10
                elif mn == "SEP":
                    m8, x8 = m8 or bool(val & 0x20), x8 or bool(val & 0x10)
                elif mn == "PHP":
                    stack = stack + ((m8, x8),)
                elif mn == "PLP" and stack:
                    (m8, x8), stack = stack[-1], stack[:-1]
                elif mn in ("RTS", "RTL"):
                    result = result or (m8, x8)
                    break
                elif mn in ("RTI", "STP", "BRK", "COP"):
                    break
                elif mode in ("rel", "rell"):
                    bits = 8 * (size - 1)
                    dest = bank | ((addr + size + val - ((1 << bits) if val >> (bits - 1) else 0)) & 0xFFFF)
                    if mn in ("BRA", "BRL"):
                        addr = dest
                        continue
                    if mn != "PER":
                        todo.append((dest, m8, x8, stack))
                elif mn == "JMP":
                    if mode in ("abs", "long"):
                        dest = norm(val if mode == "long" else bank | val)
                        self.callers[dest].add(addr)
                        addr = dest
                        continue
                    if mode == "iabsx":
                        for dest in self.table(bank | val):
                            self.callers[dest].add(addr)
                            todo.append((dest, m8, x8, stack))
                    else:
                        self.unknown.add(addr)
                    break
                elif mn == "JML":
                    if mode == "long":
                        dest = norm(val)
                        self.callers[dest].add(addr)
                        addr = dest
                        continue
                    self.unknown.add(addr)
                    break
                elif mn == "JSR":
                    if mode == "abs":
                        m8, x8 = self.call(bank | val, m8, x8, addr)
                    else:
                        flags = [self.call(t, m8, x8, addr) for t in self.table(bank | val)]
                        if flags:
                            m8, x8 = flags[0]
                elif mn == "JSL":
                    m8, x8 = self.call(val, m8, x8, addr)
                addr = nxt
        return result

    def table(self, at):
        """Entries of a jump table: words until one reaches back into the table or leaves the plausible range."""
        if at in self.tables:
            return self.tables[at]
        bank, out, low = at & 0xFF0000, [], 0x10000
        pos = at
        while (pos & 0xFFFF) < low and len(out) < 256:
            w = int.from_bytes(ROM[off(pos):off(pos) + 2], "little")
            if w < 0x100:
                break
            if w > (at & 0xFFFF):
                low = min(low, w)
            out.append(bank | w)
            pos += 2
        self.tables[at] = out
        return out


def text(addr, ins):
    m8, x8, size, mn, mode, val = ins
    raw = ROM[off(addr):off(addr) + size]
    if mode in ("immM", "immX"):
        arg = f"#${val:0{2 * (size - 1)}X}"
    elif mode in ("rel", "rell"):
        bits = 8 * (size - 1)
        arg = f"${(addr + size + val - ((1 << bits) if val >> (bits - 1) else 0)) & 0xFFFF:04X}"
    elif mode == "bm":
        arg = f"${raw[2]:02X},${raw[1]:02X}"
    else:
        arg = D.FMT.get(mode, "").format(val)
    return f"{addr:06X} {'m' if m8 else 'M'}{'x' if x8 else 'X'} {raw.hex():8s} {mn} {arg}".rstrip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entry", action="append", default=[])
    ap.add_argument("--exec", action="append", default=[], help="exec.txt files written by execlog.lua")
    ap.add_argument("--out", default="work/dis/trace.txt")
    a = ap.parse_args()
    t = Trace()
    for vec in (0xFFFC, 0xFFEA, 0xFFEE):
        t.call(0xC00000 | int.from_bytes(ROM[vec:vec + 2], "little"), True, True, None)
    for e in a.entry:
        addr, _, flags = e.partition(":")
        t.call(int(addr, 16), "m" in (flags or "mX"), "x" in (flags or "mX"), None)
    missed, ran = 0, set()
    for name in a.exec:
        ran |= {int(x[:6], 16) for x in Path(name).read_text().split("\n") if x.strip()}
        for line in Path(name).read_text().split("\n"):
            if not line.strip():
                continue
            addr, flags = int(line[:6], 16), line[7:]
            have = t.ins.get(addr)
            if have and have[:2] == ("m" in flags, "x" in flags):
                continue
            missed += 1
            t.ins = {k: v for k, v in t.ins.items() if k != addr} if have else t.ins  # the run's widths win
            t.call(addr, "m" in flags, "x" in flags, None)
    inside = {p + i for p in ran if p in t.ins for i in range(1, t.ins[p][2])} - ran
    t.ins = {k: v for k, v in t.ins.items() if k not in inside}  # a wrong width guess overlaps code that ran
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    lines, last = [], None
    for addr in sorted(t.ins):
        if last is not None and addr != last:
            lines.append("")
        if addr in t.callers:
            lines.append("; <- " + " ".join(f"{c:06X}" for c in sorted(t.callers[addr])[:12]))
        lines.append(text(addr, t.ins[addr]))
        last = addr + t.ins[addr][2]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    by = defaultdict(int)
    for addr, ins in t.ins.items():
        by[addr >> 16] += ins[2]
    print("bytes of code per bank:", {f"{b:02X}": n for b, n in sorted(by.items())})
    print("width conflicts:", len(t.conflicts), "| indirect jumps not followed:",
          " ".join(f"{u:06X}" for u in sorted(t.unknown)))
    print("jump tables:", " ".join(f"{k:06X}x{len(v)}" for k, v in sorted(t.tables.items())))


if __name__ == "__main__":
    main()
