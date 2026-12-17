"""Minimal IVTFF 2.0 reader (read-only) for the Q51 replication.

Reproduces the conventions of alxbouchard/voynich-research
research/2026-12-12-unites-de-lecture/images/{labels.py,successor.py}:
locus lines and page headers, strict EVA tokenisation, EVA sign marker.
"""
import re
from collections import defaultdict

PAGE = re.compile(r"<(f\w+)>\s+<!(.*)>")
LOC = re.compile(r"<(f\w+)\.(\d+\w*),(.)([A-Z]\w)>\s*(.*)")
SIGN = re.compile(r"c[kptf]h|ch|sh|[a-z]")


def read_lines(path):
    with open(path, "rb") as f:
        return f.read().decode("latin-1").splitlines()


def parse(path):
    """Return (inventory keyed by page.line, page metadata dict)."""
    inv, pages = {}, {}
    for n, line in enumerate(read_lines(path), 1):
        p = PAGE.fullmatch(line)
        if p:
            pages[p[1]] = dict(re.findall(r"\$(\w)=(\w+)", p[2]))
            continue
        m = LOC.fullmatch(line)
        if not m:
            continue
        page, num, pos, kind, raw = m.groups()
        if pos == "!":
            continue
        item = page + "." + num
        assert item not in inv, item
        assert page in pages, page
        inv[item] = dict(line=n, page=page, pos=pos, kind=kind, raw=raw.strip())
    return inv, pages


def tokens(raw):
    """successor.tokens(raw, "strict"): groups and cut positions."""
    text = re.sub(r"<![^>]*>|<@[^>]*>|<%>|<\$>", "", raw)
    text = text.translate(str.maketrans("", "", "{}!"))
    parts = re.split(r"(<[~-]>|\.)", text)
    cuts = tuple(i for i, w in enumerate(parts[1::2], 1) if w != ".")
    return [w if re.fullmatch(r"[a-z]+", w) else "" for w in parts[::2]], cuts


def marker(word):
    """labels.marker(word, "group"): tuple of EVA sign units."""
    out = tuple(SIGN.findall(word))
    assert "".join(out) == word, word
    return out
