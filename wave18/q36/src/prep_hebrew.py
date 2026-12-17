#!/usr/bin/env python3
"""Build the Hebrew control (Genesis, Sefaria) as verse lines.

Strips HTML tags, niqqud and cantillation (NFKD combining marks), merges the
five final forms into the 22 regular letters, splits on maqaf and punctuation.
Writes data/hebrew_genesis_lines.txt (one verse per line).
"""
import json
import os
import re
import unicodedata

from q36lib import DATA

FINAL = {"\u05dd": "\u05de", "\u05df": "\u05e0", "\u05da": "\u05db",
         "\u05e5": "\u05e6", "\u05e3": "\u05e4"}
SPLIT = re.compile("[^\u05d0-\u05ea]+")


def main():
    out = []
    for i in range(1, 51):
        path = os.path.join(DATA, f"gen_{i}.json")
        d = json.load(open(path))
        he = d.get("he")
        if isinstance(he, str):
            he = [he]
        for verse in he or []:
            verse = re.sub(r"<[^>]+>", "", verse)
            verse = unicodedata.normalize("NFKD", verse)
            verse = "".join(c for c in verse if not unicodedata.combining(c))
            verse = "".join(FINAL.get(c, c) for c in verse)
            toks = [t for t in SPLIT.split(verse) if t]
            if toks:
                out.append(" ".join(toks))
    path = os.path.join(DATA, "hebrew_genesis_lines.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"{len(out)} verses, {sum(len(l.split()) for l in out)} words -> {path}")


if __name__ == "__main__":
    main()
