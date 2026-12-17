#!/usr/bin/env python3
"""IVTFF parser for the Voynich transcriptions (shared, read-only inputs).

Paragraphs are segmented on the explicit IVTFF markers <%> (open) and <$>
(close), which delimit recipe entries inside lines in the pharmaceutical
section. Strict mode drops uncertain tokens (?, [], {}, (), !, ', ").
v101 glyph codes (letters/digits) are kept as-is.
"""
import re
from collections import Counter
from pathlib import Path

SHARED = Path("/home/one/.openclaw/workspace/tmp/voynich-2026-12-16")
COMMENT = re.compile(r"<!.*?;>")
LOCUS = re.compile(r"^<([^>]+)>\s*(.*)$")

def clean_token(tok):
    tok = tok.strip()
    if not tok:
        return None
    if any(c in tok for c in "?[]{}()!'\""):
        return None
    if tok.startswith("@") or tok.startswith("&"):
        return None
    return tok

def parse(path, strict=True):
    paras = []
    cur = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = COMMENT.sub("", raw)
        m = LOCUS.match(line.strip())
        if not m:
            continue
        loc, text = m.group(1), m.group(2)
        parts = loc.split(".")
        if len(parts) < 2:
            continue
        page = parts[0]
        lnum = parts[1].split(",")[0]
        # split on spaces and uncertain spaces; markers stay attached
        toks = re.split(r"[.,]", text)
        for tok in toks:
            tok = tok.strip()
            if not tok:
                continue
            opened = "<%>" in tok
            closed = "<$>" in tok
            body = tok.replace("<%>", "").replace("<$>", "")
            if opened:
                cur = {"page": page, "tokens": []}
                paras.append(cur)
            if cur is None:
                continue
            ct = clean_token(body)
            if ct:
                cur["tokens"].append((lnum, ct))
            if closed:
                cur = None
    return [p for p in paras if p["tokens"]]

SECTIONS = [
    ("herbal", 1, 66), ("astronomical", 67, 73), ("balneological", 75, 84),
    ("cosmological", 85, 86), ("zodiac", 87, 102), ("pharma", 103, 116),
]

def folio_num(page):
    m = re.match(r"f(\d+)", page)
    return int(m.group(1)) if m else None

def section(page):
    n = folio_num(page)
    if n is None:
        return "other"
    for name, a, b in SECTIONS:
        if a <= n <= b:
            return name
    return "other"

def summarize(path):
    paras = parse(path)
    by = Counter()
    rep2 = Counter(); rep3 = Counter()
    for p in paras:
        s = section(p["page"])
        by[s] += 1
        c = Counter(t for _, t in p["tokens"])
        if any(v >= 2 for v in c.values()):
            rep2[s] += 1
        if any(v >= 3 for v in c.values()):
            rep3[s] += 1
    return paras, by, rep2, rep3

if __name__ == "__main__":
    for name in ["ZL3b-n.txt", "IT2a-n.txt", "GC2a-n.txt"]:
        paras, by, rep2, rep3 = summarize(SHARED / name)
        print("==", name, "paragraphs:", len(paras))
        for s in ["herbal","astronomical","balneological","cosmological","zodiac","pharma","other"]:
            if by[s]:
                print(f"  {s:14s} paras={by[s]:5d} repeat2+={rep2[s]:5d} repeat3+={rep3[s]:5d}")
