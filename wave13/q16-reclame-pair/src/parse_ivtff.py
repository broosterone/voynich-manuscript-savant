#!/usr/bin/env python3
"""Parse IVTFF transcription files (ZL3b / IT2a / GC2a) into ordered pages -> lines -> tokens.

Tokenisation rules (fixed before any similarity test):
  * words are separated by '.' or ',' or the marker '<->';
  * <!...> comments, <%> <$> markers and {...} glyph codes are removed;
  * [a:b] alternatives keep the first reading a;
  * ? ! * ' " and stray angle brackets are removed;
  * a token is kept only if it still contains at least one letter or digit.
"""
import re, sys

def clean_token(t):
    t = re.sub(r"<[^>]*>", "", t)          # <%> <$> leftovers
    t = re.sub(r"\{.*?\}", "", t)          # {c@216;h} glyph codes
    def alt(m):
        inner = m.group(1)
        return inner.split(":")[0]
    t = re.sub(r"\[([^\]]*)\]", alt, t)     # [o:a] -> o
    t = re.sub(r"[?!*'\"\\]", "", t)
    t = t.replace("<", "").replace(">", "")
    return t

def parse(path):
    pages = {}
    order = []
    cur = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^<([^>]+)>\s*(.*)$", line)
            if not m:
                continue
            header, body = m.group(1), m.group(2)
            if re.match(r"^f\d+[rv]", header) and "." not in header:
                cur = header
                if cur not in pages:
                    pages[cur] = []
                    order.append(cur)
                continue
            if cur is None:
                continue
            body = body.replace("<->", ".")
            toks = []
            for w in re.split(r"[.,]", body):
                w = clean_token(w.strip())
                if w and re.search(r"[A-Za-z0-9]", w):
                    toks.append(w)
            pages[cur].append(toks)
    return pages, order

def folio_key(p):
    m = re.match(r"^f(\d+)([rv])", p)
    return (int(m.group(1)), 0 if m.group(2) == "r" else 1)

if __name__ == "__main__":
    path = sys.argv[1]
    pages, order = parse(path)
    print(f"pages: {len(pages)}  order entries: {len(order)}")
    print("first:", order[:4], "last:", order[-4:])
    print("total tokens:", sum(len(l) for p in pages.values() for l in p))
