#!/usr/bin/env python3
"""Q30 lib: directed two-source assembly footprint (after study 133, Codex project).

Operational reimplementation of the published protocol (PROTOCOLE.md of
research/2026-12-15-sens-de-copie), documented with every deviation in
../../REPORT.md.  Pure standard library.

Target: any word of 4-8 characters, at any rank in its line.
For each split a|b (>=2 chars each side) and distance d in 1..3:
  row above = line i-d, row below = line i+d, both with >=3 consecutive pairs.
  Reject the opportunity if either row already contains the whole target.
  For a row: m pairs (w_j, w_j+1); a = #first words starting with a;
  b = #second words ending with b; c = #pairs with both.
  Contribution = c - a*b/m (average over all permutations of partner slots).
  Residual(row) = mean over splits of that contribution.
  D = Residual(above) - Residual(below).
Blocks of 29 lines: Z = sum(block D) / sqrt(sum(block D^2)).
"""
from __future__ import annotations

import random
from collections import Counter

MAXFRAG = 6  # longest fragment indexed (target 8 -> split 6|2)


def load_lines(path, limit=None):
    lines = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                lines.append(line.split())
            if limit and len(lines) >= limit:
                break
    return lines


class RowIndex:
    """Prefix/suffix/joint pair counts of one row, for O(1) split queries."""

    __slots__ = ("m", "pref", "suf", "joint", "text")

    def __init__(self, words, maxfrag=MAXFRAG):
        pairs = list(zip(words, words[1:]))
        self.m = len(pairs)
        self.text = " ".join(words)
        pref, suf, joint = Counter(), Counter(), Counter()
        for w1, w2 in pairs:
            ps = [w1[:k] for k in range(2, min(maxfrag, len(w1)) + 1)]
            ss = [w2[-k:] for k in range(2, min(maxfrag, len(w2)) + 1)]
            for x in ps:
                pref[x] += 1
            for y in ss:
                suf[y] += 1
            for x in ps:
                for y in ss:
                    joint[(x, y)] += 1
        self.pref, self.suf, self.joint = pref, suf, joint

    def contrib(self, a, b):
        if self.m == 0:
            return 0.0
        return self.joint.get((a, b), 0) - self.pref.get(a, 0) * self.suf.get(b, 0) / self.m


def target_splits(t):
    return [(t[:i], t[i:]) for i in range(2, len(t) - 1)]


def opportunity_D(t, above, below, maxfrag=MAXFRAG):
    if above.m < 3 or below.m < 3:
        return None
    if t in above.text or t in below.text:
        return None
    vals = []
    for a, b in target_splits(t):
        vals.append(above.contrib(a, b) - below.contrib(a, b))
    if not vals:
        return None
    return sum(vals) / len(vals)


def directed_score(lines, block=29, collect=None):
    """Return Z, net rate per 1000 opportunities, opportunity count, block sums."""
    rows = [RowIndex(l) for l in lines]
    n = len(lines)
    nblocks = (n + block - 1) // block
    blockD = [0.0] * nblocks
    n_opp = 0
    per_target = []
    for i in range(n):
        bi = i // block
        for t in lines[i]:
            if not (4 <= len(t) <= 8):
                continue
            for d in (1, 2, 3):
                if i - d < 0 or i + d >= n:
                    continue
                val = opportunity_D(t, rows[i - d], rows[i + d])
                if val is None:
                    continue
                blockD[bi] += val
                n_opp += 1
                if collect is not None:
                    per_target.append((i, t, d, val))
    s = sum(blockD)
    q = sum(x * x for x in blockD)
    z = s / q ** 0.5 if q > 0 else 0.0
    rate = 1000.0 * s / n_opp if n_opp else 0.0
    out = {"z": z, "rate": rate, "n_opp": n_opp, "blockD": blockD}
    if collect is not None:
        out["per_target"] = per_target
    return out


# ---------------------------------------------------------------------------
# Graded injection family
# ---------------------------------------------------------------------------
ALPHABET = list("acdeghiklmnopqrstxy") + ["ch", "sh"]  # EVA-ish glyph units


def _mutate_chars(word, p, rng):
    out = []
    for g in word:
        if rng.random() < p:
            out.append(rng.choice(ALPHABET))
        else:
            out.append(g)
    return "".join(out)


def _eligible_pairs(row):
    """Pairs of consecutive donors both of length >= 2 (protocol: >=3 valid pairs)."""
    return [p for p in range(len(row) - 1) if len(row[p]) >= 2 and len(row[p + 1]) >= 2]


def inject(lines, rng, rate=0.1, edit=0.0, far_pair=False, whole_word=False,
           two_line=False, donor_window=3):
    """Inject a two-source assembly program into a copy of lines.

    For every target word of 4-8 chars, if a source row among the previous
    donor_window lines has >=3 valid donor pairs, attempt a change with
    probability rate.  Donors are read from the *original* text.
    left length uniform 2..min(4,len(d1)), right uniform 2..min(4,len(d2)).
    far_pair: second donor is 2-4 words after the first, not its successor.
    two_line: left donor from row i-1, right donor from row i-2 (different rows).
    whole_word: copy the first donor entire (single-source control).
    edit: each copied character is replaced with probability edit.
    """
    orig = [list(l) for l in lines]
    out = [list(l) for l in lines]
    elig = [_eligible_pairs(row) for row in orig]
    for i in range(1, len(lines)):
        for j, t in enumerate(orig[i]):
            if not (4 <= len(t) <= 8):
                continue
            srcs = [k for k in range(max(0, i - donor_window), i) if len(elig[k]) >= 3]
            if not srcs or rng.random() >= rate:
                continue
            if two_line and i >= 2 and len(elig[i - 2]) >= 3 and len(elig[i - 1]) >= 3:
                k1, k2 = i - 1, i - 2
                p1 = rng.choice(elig[k1])
                p2 = rng.choice(elig[k2])
                d1, d2 = orig[k1][p1], orig[k2][p2 + 1]
            else:
                k = rng.choice(srcs)
                row = orig[k]
                starts = elig[k]
                if far_pair:
                    starts = [p for p in starts if p + 4 < len(row)
                              and all(len(row[p + q]) >= 2 for q in (2, 3, 4))]
                    if not starts:
                        continue
                    p = rng.choice(starts)
                    d1 = row[p]
                    d2 = row[p + rng.choice([2, 3, 4])]
                else:
                    p = rng.choice(starts)
                    d1, d2 = row[p], row[p + 1]
            if whole_word:
                new = d1
            else:
                l1 = rng.randint(2, min(4, len(d1)))
                l2 = rng.randint(2, min(4, len(d2)))
                new = d1[:l1] + d2[-l2:]
            if edit:
                new = _mutate_chars(new, edit, rng)
            out[i][j] = new
    return out
