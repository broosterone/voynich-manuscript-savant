#!/usr/bin/env python3
"""Extract ordered token streams per quire from an IVTFF transcription."""
import re, sys
from parse_ivtff import parse
from quire_map import QUIRE_RANGES, BOUNDARIES

def folio_num(page):
    m = re.match(r"^f(\d+)", page)
    return int(m.group(1)) if m else None

def quire_streams(path):
    pages, order = parse(path)
    qmap = {}
    for q, a, b in QUIRE_RANGES:
        qmap[q] = []
    for p in order:
        n = folio_num(p)
        for q, a, b in QUIRE_RANGES:
            if a <= n <= b:
                qmap[q].extend((p, tok) for line in pages[p] for tok in line)
                break
    return qmap

if __name__ == "__main__":
    path = sys.argv[1]
    qmap = quire_streams(path)
    print("quire  ntok  first_page   last_page")
    for q in sorted(qmap):
        s = qmap[q]
        if s:
            print(f"{q:5d} {len(s):6d}  {s[0][0]:12s} {s[-1][0]:12s}")
        else:
            print(f"{q:5d} {0:6d}")
    print()
    print("boundary  left_ntok right_ntok")
    for q, end, nxt, bridge in BOUNDARIES:
        if not bridge or nxt is None:
            continue
        L = qmap.get(q, [])
        R = qmap.get(q + 1, [])
        print(f"{q:>2d} -> {q+1:<2d}  {len(L):6d} {len(R):6d}")
