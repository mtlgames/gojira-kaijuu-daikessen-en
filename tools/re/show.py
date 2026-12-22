"""Print a compact slice of work/dis/trace.txt: python tools/re/show.py C0808B C081CF [--x] (--x keeps M/X flags)."""
import sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
keep = "--x" in sys.argv
out = []
for line in open("work/dis/trace.txt", encoding="utf-8"):
    line = line.rstrip()
    if len(line) > 6 and line[0] != ";" and args[0].upper() <= line[:6] <= args[1].upper():
        out.append(line[2:6] + (line[6:9] if keep else "") + " " + line[19:].replace("$", "").replace(" ", ".", 1))
print(" | ".join(out))
