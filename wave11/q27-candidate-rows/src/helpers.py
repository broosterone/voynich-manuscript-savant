"""Shared helpers for the Q27 parts (posterior, attestation, IT tokens)."""
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from law import Law
from build_law import parse_it

DATA = Path(__file__).resolve().parent.parent / "data"

_LAW = None
_IT = None


def law():
    global _LAW
    if _LAW is None:
        _LAW = Law()
    return _LAW


def it_words():
    global _IT
    if _IT is None:
        _IT = [w for _, w in parse_it(DATA / "IT2a-n.txt")]
    return _IT


def attestation():
    return Counter(it_words())


def row_paths(w):
    """row -> sum of path weights, and row -> list of (x,y,z,weight)."""
    totals = defaultdict(float)
    paths = defaultdict(list)
    for row, x, y, z, weight in law().candidates(w):
        totals[row] += weight
        paths[row].append((x, y, z, weight))
    return totals, paths


def posterior(w):
    totals, _ = row_paths(w)
    z = sum(totals.values())
    if not z:
        return {}
    return {r: v / z for r, v in totals.items()}


def map_row(w):
    post = posterior(w)
    if not post:
        return None
    best = max(post.values())
    top = [r for r, p in post.items() if p == best]
    return top[0] if len(top) == 1 else None


def boundaries(w, row, path=None):
    """Internal boundaries of a row on form w: (cut1, cut2), path-independent.

    cut1 = len(S1+S2+S3); cut2 = len(w) - len(S5).
    """
    a, b, c, d = law().rows[row]
    cut1 = len(a) + len(b) + len(c)
    cut2 = len(w) - len(d)
    out = []
    for p in (cut1, cut2):
        if 0 < p < len(w) and p not in out:
            out.append(p)
    return out


def all_boundaries(w, row, path):
    """Row boundaries plus the two S4 sub-slot boundaries of a given path."""
    x, y, z, _ = path
    a, b, c, d = law().rows[row]
    cut1 = len(a) + len(b) + len(c)
    out = [cut1]
    for frag in (x, y):
        cut1 += len(frag)
        out.append(cut1)
    out.append(len(w) - len(d))
    return sorted({p for p in out if 0 < p < len(w)})


def map_path(w):
    """Highest-weight path of the MAP row (for sub-slot boundaries only)."""
    row = map_row(w)
    if row is None:
        return None, None
    _, paths = row_paths(w)
    path = max(paths[row], key=lambda p: p[3])
    return row, path


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)
