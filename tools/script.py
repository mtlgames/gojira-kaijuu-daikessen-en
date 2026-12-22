"""The translatable text in script/: moves.json (string text, read by the build) and pictures.json (text drawn as graphics).

    python -X utf8 tools/script.py dump     write script/moves.json from the original ROM; English and notes already there stay

moves.json: one entry per line of the 8 move list pages, in ROM order. The page is before + text + after of its entries:
`before` and `after` hold the control codes (cursor blinks, line ends), so a translator only sees the text. `raw` is there when
the ROM spells `jp` with a second copy of a glyph. pictures.json is typed by hand from the pictures; `res` is the resource.
"""
import json
import re
import sys

import movetext

SCRIPT = movetext.ROOT / "script"
MOVES, PICTURES = SCRIPT / "moves.json", SCRIPT / "pictures.json"
BLINKS = "(?:<on><off>)*"
LINE = re.compile(f"({BLINKS})(.+?)({BLINKS}<namebr>(?:<br>)?(?:<end>)?)")
MAX = 224  # hi-res dots from column $12 to the screen edge (docs/re/text.md)


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def readable(raw):
    return raw.replace("<sp>", " ").replace("<su2>", "ス")


def codes(text):
    return text.replace(" ", "<sp>")


def extract(rom):
    """The entries of moves.json without English."""
    table, out = movetext.load_table(), []
    for page, at, data in movetext.pages(rom):
        text = movetext.decode(data, table)
        lines = LINE.findall(text)
        if "".join(map("".join, lines)) != text:
            raise ValueError(f"page {page} has something besides text lines: {text}")
        for n, (before, raw, after) in enumerate(lines):
            at += len(movetext.encode(before, table))
            entry = {"id": f"move_{page}_{n}", "ptr": f"C0:{movetext.POINTERS + page * 2:04X}", "addr": f"C0:{at:04X}",
                     "box": "move_name" if n else "move_title", "max": MAX, "jp": readable(raw), "en": "",
                     "before": before, "after": after}
            if codes(entry["jp"]) != raw:
                entry["raw"] = raw
            out.append(entry)
            at += len(movetext.encode(raw + after, table))
    return out


def texts(entries, english=True):
    """The 8 pages as text for movetext.pack; a line without English stays Japanese."""
    pages = {}
    for e in entries:
        text = codes(english and e["en"] or e.get("raw") or e["jp"])
        pages[e["ptr"]] = pages.get(e["ptr"], "") + e["before"] + text + e["after"]
    return [pages[ptr] for ptr in sorted(pages)]


def merge(fresh, old):
    """Fresh entries with the English and notes of the old ones; refuses to drop a translated entry."""
    old = {e["id"]: e for e in old}
    lost = [i for i, e in old.items() if e["en"] and i not in {f["id"] for f in fresh}]
    if lost:
        raise ValueError(f"these translated entries are not in the ROM: {lost}")
    return [e | {k: v for k, v in old.get(e["id"], {}).items() if k in ("en", "notes")} for e in fresh]


def dump():
    entries = merge(extract(movetext.ROM.read_bytes()), load(MOVES))
    SCRIPT.mkdir(exist_ok=True)
    MOVES.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(entries)} lines -> {MOVES.relative_to(movetext.ROOT).as_posix()}")


if __name__ == "__main__":
    if sys.argv[1:] != ["dump"]:
        sys.exit(__doc__)
    dump()
