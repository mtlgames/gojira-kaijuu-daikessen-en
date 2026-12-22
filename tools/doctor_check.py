"""Phase 0 check: the skill's doctor with --guard, and the build + cold-boot smoke.

    python -X utf8 tools/doctor_check.py

The two don't depend on each other, so they run at the same time. Exit 0 only when both pass.
A plain `python` command, so it runs the same from cmd.exe, PowerShell and sh: cmd.exe would leave
"$(python tools/skill.py)" unexpanded.
"""
import subprocess
import sys
import time
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def start(*args):
    return subprocess.Popen(PY + [str(a) for a in args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")


def main():
    began = time.monotonic()
    if subprocess.run(PY + ["build.py"], cwd=ROOT).returncode:
        return 1
    running = {
        "doctor": start(Path(SCRIPTS) / "doctor.py", ".", "--guard"),
        "smoke": start(Path(SCRIPTS) / "emu.py", "build/gojira_en.sfc", "--out", "work/qa/smoke",
                       "--route", "tools/routes/boot.txt", "--smoke"),
    }
    failed = False
    for name, proc in running.items():
        out, _ = proc.communicate()
        print(f"== {name} (exit {proc.returncode}, {time.monotonic() - began:.0f} s)\n{out.rstrip()}", flush=True)
        failed |= proc.returncode != 0
    print("phase 0:", "FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
