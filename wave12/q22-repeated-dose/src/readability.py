#!/usr/bin/env python3
"""Readability audit: how many tokens are strict-readable, runs, commas."""
import sys, re
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from parse_ivtff import COMMENT, LOCUS, SHARED

def audit(name):
    total = dropped = commas = 0
    runs = 0; runlens = []
    for raw in (SHARED / name).read_text(encoding="utf-8", errors="replace").splitlines():
        line = COMMENT.sub("", raw)
        m = LOCUS.match(line.strip())
        if not m:
            continue
        loc, text = m.group(1), m.group(2)
        page = loc.split(".")[0]
        if not re.match(r"f(10[3-9]|11[0-6])", page):
            continue
        for tok in re.split(r"([.,])", text):
            tok = tok.strip()
            if not tok: continue
            if tok == ".":
                continue
            if tok == ",":
                commas += 1
                continue
            total += 1
            if any(c in tok for c in "?[]{}()!'\"") or tok.startswith("@"):
                dropped += 1
            else:
                runlens.append(1)
    print(name, "pharma tokens", total, "dropped", dropped, f"({100*dropped/total:.1f}%)", "commas", commas)

for n in ["ZL3b-n.txt", "IT2a-n.txt", "GC2a-n.txt"]:
    audit(n)
