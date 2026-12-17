"""Rebuild the exact GenB law of the lossy generator (study 136 reconstruction).

Inputs: IT2a-n.txt (EVA-T), sub4_decomposition.json (upstream analysis file).
Output: law.json.gz with rows, sub4 distributions and the form -> candidates index.

A row is (S1, S2, S3, S5); a form is produced as
    S1 + S2 + S3 + x + y + z + S5      (x in sub4a, y in sub4b, z in sub4c)
and 'd' if the concatenation is empty.  The weight of one path is
    n(row) * n(x) * n(y) * n(z).
"""
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"

# Word pattern of the upstream slot model (Stolfi-style slots), copied verbatim.
GALLOWS = r'(?:ckh|cth|cph|cfh|kh|th|ph|fh|k|t|p|f)'
WORD_PATTERN = re.compile(
    r'^'
    r'(?P<slot1>(?:qo|[odsy]))?'
    r'(?P<slot2>(?:ch|sh|[lr]|ol|al))?'
    r'(?P<slot3>' + GALLOWS + r')?'
    r'(?P<slot4>(?:eee|ee|e|o|a|ch|sh|h)*)'
    r'(?P<slot5>(?:ai+n|ai+r|ai+m|i+n|i+r|dy|edy|eedy|eey|ey|ol|or|al|am|an|ar|y|d|l|r|s|m|n))?'
    r'$'
)


def parse_it(path):
    """Same extraction as the upstream parse_ivtff.py (IT2a-n.txt)."""
    words = []
    for line in path.read_text(encoding="latin-1").splitlines():
        line = line.rstrip()
        if line.startswith("#") or not line.strip():
            continue
        if not re.match(r'^<(f\d+[rv]\d?\.\d+),[^>]+>\s+(.*)', line):
            continue
        m = re.match(r'^<(f\d+[rv]\d?\.\d+),[^>]+>\s+(.*)', line)
        text = m.group(2)
        text = re.sub(r'<%>', '', text)
        text = re.sub(r'<\$>', '', text)
        text = re.sub(r'<->', '.', text)
        text = re.sub(r'[{}]', '', text)
        text = re.sub(r'<[^>]*>', '', text)
        for w in text.split('.'):
            w = w.strip()
            if not w:
                continue
            if re.match(r'^[\?\s\*]+$', w):
                continue
            words.append((m.group(1), w))
    return words


def form(row, x, y, z):
    a, b, c, d = row
    return a + b + c + x + y + z + d or 'd'


def main():
    sub = json.loads((DATA / "sub4_decomposition.json").read_text())
    subs = []
    for key in ("sub4a", "sub4b", "sub4c"):
        dist = {("" if k == "(empty)" else k): v for k, v in sub[key].items()}
        assert sum(dist.values()) == 29420, key
        subs.append(dist)

    rows = Counter()
    for _, w in parse_it(DATA / "IT2a-n.txt"):
        m = WORD_PATTERN.fullmatch(w)
        if m:
            rows[tuple(m[i] or '' for i in (1, 2, 3, 5))] += 1
    print("rows", len(rows), "tokens", rows.total())
    assert (len(rows), rows.total()) == (879, 29973)

    # form -> list of (row index, x, y, z, weight)
    row_list = sorted(rows)
    row_index = {r: i for i, r in enumerate(row_list)}
    candidates = defaultdict(list)
    paths = 0
    for row, n in rows.items():
        a, b, c, d = row
        prefix = a + b + c
        for x, i in subs[0].items():
            for y, j in subs[1].items():
                for z, k in subs[2].items():
                    w = prefix + x + y + z + d or 'd'
                    candidates[w].append((row_index[row], x, y, z, n * i * j * k))
                    paths += 1
    total = 29973 * 29420 ** 3
    assert paths == 52740, paths
    assert len(candidates) == 51068, len(candidates)
    assert sum(v[4] for c in candidates.values() for v in c) == total
    print("forms", len(candidates), "paths", paths, "total weight ok")

    out = {
        "rows": [list(r) for r in row_list],
        "row_counts": [rows[r] for r in row_list],
        "sub4": [subs[0], subs[1], subs[2]],
        "candidates": {w: v for w, v in candidates.items()},
    }
    with gzip.open(DATA / "law.json.gz", "wt") as f:
        json.dump(out, f)
    print("saved", DATA / "law.json.gz")


if __name__ == "__main__":
    main()
