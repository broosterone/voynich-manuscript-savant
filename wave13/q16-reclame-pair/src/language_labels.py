#!/usr/bin/env python3
"""Extract Currier language (A/B) per page from ZL comment lines, then per quire."""
import re, sys
from collections import Counter
from extract_quires import folio_num
from quire_map import QUIRE_RANGES

def page_languages(path):
    labels = {}
    cur = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\n")
            m = re.match(r"^<([^>]+)>\s*(.*)$", line)
            if m and re.match(r"^f\d+[rv]", m.group(1)) and "." not in m.group(1):
                cur = m.group(1)
                continue
            if cur and line.startswith("#"):
                mm = re.search(r"Currier'?s? [Ll]anguage ([AB])", line)
                if mm:
                    labels[cur] = mm.group(1)
    return labels

def quire_languages(path):
    labels = page_languages(path)
    out = {}
    for q, a, b in QUIRE_RANGES:
        c = Counter(v for p, v in labels.items() if a <= folio_num(p) <= b)
        out[q] = c.most_common(1)[0][0] if c else "?"
    return out, labels

if __name__ == "__main__":
    ql, pl = quire_languages(sys.argv[1])
    print("pages with label:", len(pl))
    print({q: ql[q] for q in sorted(ql)})
