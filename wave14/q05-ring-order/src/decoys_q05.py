"""Decoys and controls used by the Q05 experiment."""
import random
from collections import defaultdict

from corpus_q05 import DRAW, extremities
from rules_q05 import sig, sign


def slices(tab, kind, full_blocks):
    """S159 block formation; raw fields are kept (drawings consume no slot)."""
    out = []
    for (sheet, page), values in tab.items():
        starts = [i for i, word in enumerate(values) if word != DRAW]
        n = len(starts)
        if n < 18:
            continue
        if full_blocks:
            pieces = [values[starts[i]:starts[i + 30] if i + 30 < n else len(values)]
                      for i in range(0, n - 29, 30)]
        else:
            pieces = [values]
        for idx, part in enumerate(pieces, 1):
            out.append(dict(kind=kind, sheet=sheet, page=page, idx=idx, groups=list(part)))
    return out


def conceal(words, rng):
    rotation = rng.randrange(len(words))
    sequence = words[rotation:] + words[:rotation]
    direction = rng.choice([-1, 1])
    seen = sequence[::direction]
    return seen, direction, rotation


def no_message(rng):
    """S159 fabricated links: endings y/l, next start q/o, random middle."""
    endings = rng.choices('yl', k=30)
    return [('q' if endings[i - 1] == 'y' else 'o') + rng.choice(['ax', 'ee', 'zz', 'sh']) + y
            for i, y in enumerate(endings)]


def _euler(start, end, adj, rng, circuit_mode=False):
    """Randomised Hierholzer path from start to end (or circuit)."""
    stack = [start]
    out = []
    while stack:
        v = stack[-1]
        if adj[v]:
            j = rng.randrange(len(adj[v]))
            u = adj[v][j]
            adj[v][j] = adj[v][-1]
            adj[v].pop()
            stack.append(u)
        else:
            out.append(stack.pop())
    out.reverse()
    assert out[0] == start
    if circuit_mode:
        assert out[-1] == start
    else:
        assert out[-1] == end
    return out


def _segments(raw):
    """Circular maximal runs of groups with a signature; None positions kept."""
    n = len(raw)
    bad = [i for i in range(n) if sig(raw[i]) is None]
    if not bad:
        return [list(range(n))], True
    segs = []
    for k, b in enumerate(bad):
        nxt = bad[(k + 1) % len(bad)]
        seg = [(b + 1 + t) % n for t in range((nxt - b - 1) % n)]
        if seg:
            segs.append(seg)
    return segs, False


def pair_preserving(raw, rng):
    """Rearrange groups while preserving the directed signature-transition multiset.

    Uncertain groups stay in place; inside each readable segment the first and
    last group are fixed (the closing edge is kept for a whole clean ring).
    """
    raw = list(raw)
    n = len(raw)
    segs, circular = _segments(raw)
    out = list(raw)
    for seg in segs:
        m = len(seg)
        if m < 3:
            continue
        groups = [raw[i] for i in seg]
        sigs = [sig(g) for g in groups]
        adj = defaultdict(list)
        if circular and m == n:
            for i in range(m):
                adj[sigs[i]].append(sigs[(i + 1) % m])
            start = end = sigs[0]
            path = _euler(start, end, adj, rng, circuit_mode=True)
            slots = path[:-1]
            fixed = {0: groups[0]}
        else:
            for i in range(m - 1):
                adj[sigs[i]].append(sigs[i + 1])
            path = _euler(sigs[0], sigs[-1], adj, rng)
            slots = path
            fixed = {0: groups[0], m - 1: groups[-1]}
        assert len(slots) == m
        pool = defaultdict(list)
        for pos, g in enumerate(groups):
            if pos not in fixed:
                pool[sig(g)].append(g)
        new_groups = []
        for pos, s in enumerate(slots):
            if pos in fixed:
                new_groups.append(fixed[pos])
            else:
                j = rng.randrange(len(pool[s]))
                new_groups.append(pool[s].pop(j))
        for pos, g in zip(seg, new_groups):
            out[pos] = g
    return out


def shuffle_groups(raw, rng):
    items = list(raw)
    rng.shuffle(items)
    return items
