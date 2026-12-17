#!/usr/bin/env python3
"""Brute-force checks of the two exact searches used by q21.py."""
import itertools
import random
import sys
sys.path.insert(0, 'src')
from q21 import pair_dp, nested_dp
from collections import Counter


def brute_pair(lst, A, B, C):
    caps = {A: 5, B: 2, C: 1}
    n = len(lst)
    for comb in itertools.combinations(range(n), 8):
        idx = sorted(lst[i][0] for i in comb)
        if any(idx[j + 1] == idx[j] + 1 for j in range(7)):
            continue
        cnt = Counter(lst[i][1] for i in comb)
        if all(cnt.get(k, 0) >= v for k, v in caps.items()):
            return True
    return False


def brute_nested(lst):
    n = len(lst)
    for comb in itertools.combinations(range(n), 8):
        ks = Counter(lst[i][1] for i in comb)
        if ks != Counter({0: 5, 1: 1, 2: 2}):
            continue
        pos = sorted(lst[i][0] for i in comb)
        if all(pos[j + 1] - pos[j] >= 4 for j in range(7)):
            return True
    return False


rng = random.Random(7)
fail = 0
trials = 0
for _ in range(300):
    n = rng.randint(8, 13)
    idx = sorted(rng.sample(range(30), n))
    amts = [rng.choice('abcde') for _ in range(n)]
    lst = list(zip(idx, amts))
    A, B, C = rng.sample('abcde', 3)
    trials += 1
    if pair_dp(lst, A, B, C) != brute_pair(lst, A, B, C):
        fail += 1
for _ in range(300):
    n = rng.randint(8, 12)
    starts = sorted(rng.sample(range(40), n))
    ks = [rng.choice([0, 1, 2]) for _ in range(n)]
    lst = list(zip(starts, ks))
    trials += 1
    if nested_dp(lst) != brute_nested(lst):
        fail += 1
print('trials', trials, 'mismatches', fail)
sys.exit(1 if fail else 0)
