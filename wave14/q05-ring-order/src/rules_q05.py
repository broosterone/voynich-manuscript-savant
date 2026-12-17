"""Orientation rules for ring sequences (R0-R3) and shared preparation.

R0 is the S159 first-order boundary rule (Reader in direction159.py).
R1, R2 and R3 are the new rules fixed in PRE-REGISTRATION.md.
"""
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from string import ascii_lowercase

from corpus_q05 import CLEAN, EDITIONS, corpus, extremities

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPLIT = ROOT / 'data/codex-src/split.json'
EPS = 1e-9


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def paired(sequence):
    return list(zip(sequence, sequence[1:] + sequence[:1]))


def prepare_raw(edition, split):
    """S159 prepare loop, but keeping the raw fields of each line."""
    old = json.loads(SPLIT.read_text(encoding='utf-8'))
    learn, check = [set(old[part]) for part in ('fit', 'test')]
    assert not learn.intersection(check)
    hold = set('HIJKLN')
    train, ordinary, local, train_sheets = [], defaultdict(list), defaultdict(list), set()
    for line in corpus(edition, 'prose').values():
        sheet = line.sheet
        fs = line.fields(split)
        if line.hand == '4' and sheet[0] in 'IJ' and line.kind in ('P0', 'P1', 'Pb'):
            local[sheet, line.page].extend(fs)
        if sheet[0] in hold or line.kind != 'P0':
            continue
        if sheet in learn:
            train.append(list(fs))
            train_sheets.add(sheet)
        elif sheet in check:
            ordinary[sheet, line.page].extend(fs)
        else:
            raise AssertionError(sheet)
    return dict(train=train, ordinary=ordinary, local=local, train_sheets=train_sheets)


def clean(x):
    return x if x is not None and CLEAN.fullmatch(x) else None


def sig(x):
    x = clean(x)
    return None if x is None else x[0] + x[-1]


def length_bin(x):
    x = clean(x)
    return None if x is None else min(len(x), 8)


class Reader:
    """R0: S159 first-order boundary PMI (direction159.Reader, unchanged)."""

    def __init__(self, training):
        self.counts = counts = Counter()
        for line in training:
            for x, y in zip(line, line[1:]):
                if x is not None and y is not None:
                    counts[x[-1], y[0]] += 1
        keys = [(i, j) for i in ascii_lowercase for j in ascii_lowercase]
        total = sum(counts.values()) + len(keys) / 2
        exits = {i: sum(counts[i, j] + .5 for j in ascii_lowercase) for i in ascii_lowercase}
        entries = {j: sum(counts[i, j] + .5 for i in ascii_lowercase) for j in ascii_lowercase}
        self.table = {(i, j): math.log2((counts[i, j] + .5) * total / (exits[i] * entries[j]))
                      for i, j in keys}

    def weight(self, x, y):
        if x is None or y is None:
            return 0.
        return self.table[x[-1], y[0]] - self.table[y[-1], x[0]]

    def features(self, raw):
        return [extremities(x) for x in raw]

    def score(self, raw):
        items = self.features(raw)
        return math.fsum(self.weight(x, y) for x, y in paired(items))


class Boundary2:
    """R1: boundary 2-gram PMI, alpha = 702 one- and two-letter strings."""

    ALPHA = [c for c in ascii_lowercase] + [a + b for a in ascii_lowercase for b in ascii_lowercase]
    INDEX = {s: i for i, s in enumerate(ALPHA)}

    def __init__(self, training):
        counts = Counter()
        for line in training:
            items = [clean(x) for x in line]
            for x, y in zip(items, items[1:]):
                if x is None or y is None:
                    continue
                counts[x[-2:], y[:2]] += 1
        n = len(self.ALPHA)
        total = sum(counts.values()) + n * n / 2
        exits = defaultdict(float)
        entries = defaultdict(float)
        for (a, b), c in counts.items():
            exits[a] += c
            entries[b] += c
        self.table = {}
        for a in self.ALPHA:
            for b in self.ALPHA:
                self.table[a, b] = math.log2((counts[a, b] + .5) * total /
                                             ((exits[a] + n / 2) * (entries[b] + n / 2)))

    def weight(self, x, y):
        x, y = clean(x), clean(y)
        if x is None or y is None:
            return 0.
        a, b = x[-2:], y[:2]
        return self.table[a, b] - self.table[y[-2:], x[:2]]

    def score(self, raw):
        return math.fsum(self.weight(x, y) for x, y in paired(list(raw)))


class Cond2:
    """R2: conditional distance-2 score on extremity signatures."""

    SIGMA = [a + b for a in ascii_lowercase for b in ascii_lowercase]

    def __init__(self, training, kappa=10.):
        bigram = Counter()
        trigram = Counter()
        context = Counter()
        for line in training:
            items = [sig(x) for x in line]
            for b, c in zip(items, items[1:]):
                if b is not None and c is not None:
                    bigram[b, c] += 1
            for a, b, c in zip(items, items[1:], items[2:]):
                if a is not None and b is not None and c is not None:
                    trigram[a, b, c] += 1
                    context[b, a] += 1
        n = len(self.SIGMA)
        self.b_den = {b: sum(bigram[b, c] for c in self.SIGMA) + n / 2 for b in self.SIGMA}
        self.bigram = bigram
        self.trigram = trigram
        self.context = context
        self.n = n
        self.kappa = kappa

    def log_bigram(self, b, c):
        return math.log2((self.bigram[b, c] + .5) / self.b_den[b])

    def log_trigram(self, a, b, c):
        n_abc = self.trigram[a, b, c]
        lam = n_abc / (n_abc + self.kappa)
        ml = n_abc / self.context[b, a] if self.context[b, a] else 0.
        return math.log2(lam * ml + (1 - lam) * 2 ** self.log_bigram(b, c)) if lam > 0 else self.log_bigram(b, c)

    def weight(self, a, b, c):
        if a is None or b is None or c is None:
            return 0.
        return self.log_trigram(a, b, c) - self.log_trigram(c, b, a)

    def score(self, raw):
        items = [sig(x) for x in raw]
        n = len(items)
        return math.fsum(self.weight(items[i], items[(i + 1) % n], items[(i + 2) % n])
                         for i in range(n))


class LengthRule:
    """R3: group-length transition PMI difference."""

    BINS = list(range(1, 9))

    def __init__(self, training):
        counts = Counter()
        for line in training:
            items = [length_bin(x) for x in line]
            for x, y in zip(items, items[1:]):
                if x is not None and y is not None:
                    counts[x, y] += 1
        n = len(self.BINS)
        total = sum(counts.values()) + n * n / 2
        exits = {i: sum(counts[i, j] + .5 for j in self.BINS) for i in self.BINS}
        entries = {j: sum(counts[i, j] + .5 for i in self.BINS) for j in self.BINS}
        self.table = {(i, j): math.log2((counts[i, j] + .5) * total / (exits[i] * entries[j]))
                      for i in self.BINS for j in self.BINS}

    def weight(self, x, y):
        x, y = length_bin(x), length_bin(y)
        if x is None or y is None:
            return 0.
        return self.table[x, y] - self.table[y, x]

    def score(self, raw):
        return math.fsum(self.weight(x, y) for x, y in paired(list(raw)))
