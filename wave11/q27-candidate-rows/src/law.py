"""Shared helpers for the Q27 study: load the GenB law, compute row posteriors."""
import gzip
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


class Law:
    def __init__(self):
        with gzip.open(DATA / "law.json.gz", "rt") as f:
            import json
            obj = json.load(f)
        self.rows = [tuple(r) for r in obj["rows"]]
        self.row_counts = obj["row_counts"]
        self.sub4 = obj["sub4"]
        self.cand = {w: v for w, v in obj["candidates"].items()}

    def candidates(self, w):
        return self.cand.get(w, [])

    def row_posterior(self, w):
        cands = self.candidates(w)
        total = sum(c[4] for c in cands)
        post = defaultdict(float)
        if not total:
            return post, 0
        for row, x, y, z, weight in cands:
            post[row] += weight / total
        return post, total

    def map_row(self, w):
        post, _ = self.row_posterior(w)
        if not post:
            return None
        best = max(post.values())
        top = [r for r, p in post.items() if p == best]
        return top[0] if len(top) == 1 else None

    def boundaries(self, row, x='', y='', z=''):
        a, b, c, d = self.rows[row]
        cut1 = len(a) + len(b) + len(c)
        cut2 = cut1 + len(x) + len(y) + len(z)
        return cut1, cut2
