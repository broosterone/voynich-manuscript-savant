"""POST HOC diagnostic: a decoy built with R1's own connections.

Not pre-registered. It shows the symmetry of the S159 decoy argument: any
finite rule can be matched by a decoy built from its own statistics.
"""
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from corpus_q05 import CLEAN, EDITIONS, check_inputs
from decoys_q05 import no_message
from rules_q05 import Boundary2, Reader, prepare_raw, sign

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def bigram_decoy(rng, words, counts_by_a, words_by_prefix):
    w = rng.choice(words)
    seq = [w]
    for _ in range(29):
        a = w[-2:]
        options = counts_by_a[a]
        total = sum(options.values())
        r = rng.random() * total
        acc = 0
        b = None
        for cand, cnt in options.items():
            acc += cnt
            if r <= acc:
                b = cand
                break
        pool = words_by_prefix.get(b) or words
        w = rng.choice(pool)
        seq.append(w)
    return seq


def main():
    check_inputs()
    out = {}
    for edition in ('ZL',):
        prep = prepare_raw(edition, False)
        train = prep['train']
        words = sorted({w for line in train for w in line if CLEAN.fullmatch(w)})
        counts = Counter()
        for line in train:
            for x, y in zip(line, line[1:]):
                if CLEAN.fullmatch(x) and CLEAN.fullmatch(y):
                    counts[x[-2:], y[:2]] += 1
        by_a = defaultdict(Counter)
        for (a, b), c in counts.items():
            by_a[a][b] += c
        by_prefix = defaultdict(list)
        for w in words:
            by_prefix[w[:2]].append(w)
        r0 = Reader([[x[0] + x[-1] if CLEAN.fullmatch(x) else None for x in line] for line in train])
        r1 = Boundary2(train)
        rng = random.Random(777001)
        res = {'R0': Counter(), 'R1': Counter()}
        for _ in range(1000):
            seq = bigram_decoy(rng, words, by_a, by_prefix)
            res['R0'][sign(r0.score(seq))] += 1
            res['R1'][sign(r1.score(seq))] += 1
        out[edition] = {k: dict(positive=v[1], tied=v[0], negative=v[-1]) for k, v in res.items()}
        print(edition, out[edition])
        # the S159 decoy for comparison
        rng = random.Random(1590101)
        seqs = [no_message(rng) for _ in range(1000)]
        out['s159_decoy'] = {}
        for name, rule in [('R0', r0), ('R1', r1)]:
            v = Counter(sign(rule.score(s)) for s in seqs)
            out['s159_decoy'][name] = dict(positive=v[1], tied=v[0], negative=v[-1])
        print('s159 decoy', out['s159_decoy'])
    json.dump(out, (ROOT / 'data/derived/arms_race.json').open('w'), indent=1)


if __name__ == '__main__':
    main()
