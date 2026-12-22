"""One-command check: every test, the translation lint, no open line in docs/polish.md. The pre-commit hook runs this.

    python -X utf8 tools/check.py [--full]

--full adds the checks that need the skill and work/ (screenshots, verdicts), which a fresh clone doesn't have: the width gate
(tools/box_check.py) and the story verdict (tools/translate_check.py). It is the check of phase 7.

The steps don't depend on each other, so they run at the same time. Exit 0 only when every step passes.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]
POLISH = ROOT / "docs" / "polish.md"


def steps(full):
    for test in sorted((ROOT / "tests").glob("test_*.py")):
        yield PY + ["-m", "pytest", "-q", "--durations=3", f"tests/{test.name}"]
    yield PY + ["tools/batches.py", "lint"]
    if full:
        yield PY + ["tools/box_check.py"]
        yield PY + ["tools/translate_check.py"]


def main():
    running = [(cmd, subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, encoding="utf-8", errors="replace")) for cmd in steps("--full" in sys.argv[1:])]
    failed = False
    for cmd, proc in running:
        out, _ = proc.communicate()
        print("$", " ".join(cmd[3:]), f"(exit {proc.returncode})")
        print(out.rstrip(), flush=True)
        failed |= proc.returncode != 0
    lines = re.findall(r"^- \[(.)\] .+$", POLISH.read_text(encoding="utf-8"), re.M)
    print(f"docs/polish.md: {len(lines)} notes, {lines.count(' ')} open")
    failed |= not lines or " " in lines
    print("check:", "FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
