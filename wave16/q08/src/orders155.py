"""Whole-line randomizations and exact first moments, with extremal rows held fixed.

Ported from alxbouchard/voynich-research, research/2026-12-15-fins-de-ligne/orders155.py
(public repository, read-only use). Selection-independent helpers are kept verbatim;
the calibration entry point is generalised so that the weight grid, the number of
synthetic manuscripts and the random seed can be varied (the original defaults are
kept as constants).
"""
from __future__ import annotations
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from math import comb
from types import SimpleNamespace
import numpy as np

from lines155 import hit, score

DRAWS = 19999
WEIGHTS = (1.0, 0.5, 1.25, 2.0)
SYNTH = 1000


def make_groups(runs, mode):
    out = defaultdict(list)
    for j, g in enumerate(runs):
        assert len(g) >= 4
        assert all((x.page,x.hand,x.par) == (g[0].page,g[0].hand,g[0].par) for x in g)
        key = (g[0].page,g[0].hand) if mode == "page" else j
        assert mode in ("page","paragraph")
        out[key].append(g)
    return list(out.values())


class Table:
    """A collection of runs sharing the same pool of mobile interior lines."""
    def __init__(self, group):
        inside = [x for g in group for x in g[1:-1]]
        self.m = m = len(inside)
        self.ext = len(group)
        assert m >= 2
        assert len({x.loc for g in group for x in g}) == m + 2*self.ext
        flat = inside + [g[0] for g in group] + [g[-1] for g in group]
        self.matrix = np.array([[hit(a.last,b.first) for b in flat] for a in flat],dtype=np.int16)
        pos = 0
        edges = []
        for j,g in enumerate(group):
            next_pos = pos + len(g)-2
            route = [m+j] + list(range(pos,next_pos)) + [m+self.ext+j]
            edges.extend(zip(route,route[1:]))
            pos = next_pos
        self.i,self.j = np.asarray(edges,dtype=np.int32).T
        assert pos == m and len(edges) == m+self.ext
        assert (self.i<m).sum() == (self.j<m).sum() == m
        # Each edge involving a fixed row draws a single interior row.
        # Each interior-to-interior edge draws an ordered pair of distinct rows.
        internal = self.matrix[:m,:m]
        two = int(internal.sum()-np.trace(internal))
        one = int(self.matrix[m:m+self.ext,:m].sum() + self.matrix[:m,m+self.ext:].sum())
        self.mu = Fraction(one,m)+Fraction(two*(m-self.ext),m*(m-1))

    def values(self, perms):
        # Each row is a different ordering of indices, not of individual words.
        idx = np.broadcast_to(np.arange(len(self.matrix),dtype=np.int32),
                               (len(perms),len(self.matrix))).copy()
        idx[:,:self.m] = perms
        return self.matrix[idx[:,self.i],idx[:,self.j]].sum(axis=1,dtype=np.int32)

    def draw(self,rng,n):
        original = np.broadcast_to(np.arange(self.m,dtype=np.int32),(n,self.m))
        return self.values(rng.permuted(original,axis=1))


def series(runs,mode,seed):
    rng = np.random.default_rng(seed)
    sims = np.zeros(DRAWS,dtype=np.int32)
    expect = Fraction(0)
    for group in make_groups(runs,mode):
        t = Table(group)
        sims += t.draw(rng,DRAWS)
        expect += t.mu
    return sims,expect


def one_sided(sims,observed):
    above = int((sims >= observed).sum())
    return above,(above+1)/(len(sims)+1)


def classify(g):
    assert len(g)==4
    return int(np.sign(score(g)-score([g[0],g[2],g[1],g[3]])))


def binom(wins,losses):
    n=wins+losses
    return float(Fraction(sum(comb(n,i) for i in range(wins,n+1)),2**n))


def artificial(name,n,offset=0,unique=True):
    def code(i):
        return chr(97+i//26)+chr(97+i%26) if unique else "zz"
    return [SimpleNamespace(first="r"+code(offset+i),last="s"+code(offset+i+1),
          loc=name+"."+str(i),page="p",par=name,hand="1") for i in range(n)]
