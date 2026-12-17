#!/usr/bin/env python3
"""Build the WLC lexicon used by Q42.

Sources: openscriptures/morphhb (master zip, local copy under data/).
Outputs data/wlc_lexicon.json with, per book, the list of verse words
(letters only, points and cantillation removed, clitics joined, maqqef split).
"""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
WLC = HOME / "data" / "morphhb" / "morphhb-master" / "wlc"
OUT = HOME / "data" / "wlc_lexicon.json"

FINAL = "ךםןףץ"
INTERNAL = "כמנפצ"
TABLE = str.maketrans(FINAL, INTERNAL)

def letters(s):
    return re.sub("[^\u05D0-\u05EA]", "", s)

def main():
    books = {}
    for path in sorted(p for p in WLC.glob("*.xml") if p.name != "VerseMap.xml"):
        root = ET.parse(path).getroot()
        verses = {}
        for v in root.iterfind(".//{*}verse"):
            ref = v.attrib["osisID"]
            words = []
            for w in v.findall("{*}w"):
                raw = "".join(w.itertext())
                for part in raw.split("\u05BE"):  # maqqef separates words
                    part = letters(part)
                    if part:
                        words.append(part)
            verses[ref] = words
        books[path.stem] = verses
    OUT.write_text(json.dumps(books, ensure_ascii=False, sort_keys=True))
    n = sum(len(ws) for vs in books.values() for ws in vs.values())
    print(f"books={len(books)} tokens={n} -> {OUT}")

if __name__ == "__main__":
    main()
