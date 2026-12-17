#!/usr/bin/env python3
"""Build the ZL3b-n.txt token file for the C3 solver run (read-only input).

Convention follows the project's build_data.py (wave20/q56): paragraph-type
lines only (meta marker in "@+*=~&" with second char "P"), tokens restricted
to clean lowercase EVA [a-z]+, lines with >= 2 tokens kept.
Output: data/ZL3b_tokens.txt, one line of space-separated tokens per text line.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ivtff import parse_file

ZL = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt")
CLEAN = re.compile(r"^[a-z]{1,20}$")
OUT = HERE.parent / "data" / "ZL3b_tokens.txt"

parsed = parse_file(ZL, "ZL")
lines = []
for page in parsed["page_order"]:
    for lineno in sorted(parsed["pages"][page]["lines"]):
        rec = parsed["pages"][page]["lines"][lineno]
        meta = rec["meta"]
        if not (len(meta) >= 2 and meta[0] in "@+*=~&" and meta[1] == "P"):
            continue
        toks = [t for t in rec["tokens"] if CLEAN.match(t)]
        if len(toks) < 2:
            continue
        lines.append(" ".join(toks))

OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
ntok = sum(len(l.split()) for l in lines)
nchar = sum(len(t) for l in lines for t in l.split())
print(f"{len(lines)} lines, {ntok} tokens, {nchar} EVA chars -> {OUT}")
