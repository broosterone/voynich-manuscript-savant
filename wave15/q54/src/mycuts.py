"""Forced three-piece cut: like decoupages.seg_trois but a word of length >= 3 is
always split into three non-empty pieces (MDL-optimal split points).

Adapted from alxbouchard/voynich-research research/2026-12-13-autres-decoupages/decoupages.py
(seg_trois), with the candidate set restricted. Attribution kept here.
"""
import collections
import math
import random

from decoupages import seg_deux
import essai as E


def seg_force3(compte, passes=10, graine=1, bps=E.BITS_PAR_SIGNE):
    rnd = random.Random(graine)
    ana = {w: tuple(v) for w, v in seg_deux(compte).items()}
    C = collections.defaultdict(collections.Counter)
    N = collections.Counter()
    arite = collections.Counter()

    def ajouter(w, a, s):
        n = compte[w] * s
        arite[len(a)] += n
        for c, m in a:
            C[c][m] += n
            N[c] += n
            if C[c][m] == 0:
                del C[c][m]

    for w, a in ana.items():
        ajouter(w, a, 1)
    tot = sum(compte.values())

    def cout(a, n):
        v = -n * math.log2((arite[len(a)] + n + 1) / (tot + 3))
        for c, m in a:
            k = C[c].get(m, 0)
            v += ((len(m) + 1) * bps if k == 0 else 0.0) - n * math.log2((k + n) / (N[c] + n))
        return v

    mots = sorted(compte)
    for _ in range(passes):
        rnd.shuffle(mots)
        chg = 0
        for w in mots:
            n = compte[w]
            a = ana[w]
            ajouter(w, a, -1)
            if len(w) >= 3:
                cands = [(("P", w[:i]), ("M", w[i:j]), ("S", w[j:]))
                         for i in range(1, len(w) - 1) for j in range(i + 1, len(w))]
            elif len(w) == 2:
                cands = [(("P", w[:1]), ("S", w[1:]))]
            else:
                cands = [(("U", w),)]
            b = min(cands, key=lambda x: cout(x, n))
            if b != a:
                chg += 1
            ana[w] = b
            ajouter(w, b, 1)
        if chg == 0:
            break
    return {w: list(a) for w, a in ana.items()}
