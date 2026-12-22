"""Phase 6 check: all text is English, reviewed as one story chapter, and every picture of the survey is redrawn.

    python -X utf8 tools/translate_check.py

Runs the text check and lint (tools/batches.py), writes the chapter file anew and asks the skill's qa_gate.py for a current
verdict on it (an edit to script/ after the review fails here), then tests/test_draw.py. Exit 0 only when all pass.
"""
import subprocess
import sys
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"
STEPS = (
    ["tools/batches.py", "check"],
    ["tools/batches.py", "lint"],
    ["tools/batches.py", "chapters"],
    [f"{SCRIPTS}/qa_gate.py", "init", f"{STORY}/manifest.tsv", f"{STORY}/chapters", "--glob", "*.txt"],
    [f"{SCRIPTS}/qa_gate.py", "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"],
    ["-m", "pytest", "-q", "tests/test_draw.py"],
)


def main():
    for step in STEPS:
        print("$", " ".join(step), flush=True)
        if subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT).returncode:
            print("phase 6: FAILED")
            return 1
    print("phase 6: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
