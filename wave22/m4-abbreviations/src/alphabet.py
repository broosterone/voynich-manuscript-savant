"""Fixed-alphabet mapping (M4).  See PRE-REGISTRATION.md section 6."""
from __future__ import annotations

import collections


def symbol_counts(tokens):
    c = collections.Counter()
    for t in tokens:
        c.update(t)
    return c


def letter_glyph_map(letter_counts, glyphs, distinct):
    """Rank letters by frequency (ties alphabetical) and zip with glyphs.

    Letters beyond position `distinct` all map to glyph `distinct-1`.
    """
    letters = sorted(letter_counts, key=lambda ch: (-letter_counts[ch], ch))
    m = {}
    for i, ch in enumerate(letters):
        m[ch] = glyphs[i] if i < distinct else glyphs[distinct - 1]
    return m


def map_tokens(lines, mapping, fallback):
    out = []
    for line in lines:
        toks = []
        for t in line:
            g = [mapping.get(c, fallback) for c in t]
            if g:
                toks.append(g)
        if toks:
            out.append(toks)
    return out
