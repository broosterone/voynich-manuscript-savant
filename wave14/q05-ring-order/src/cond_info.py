"""Held-out paired comparison: trigram vs bigram on prose signatures."""
import json
import math
from collections import Counter
from pathlib import Path

from corpus_q05 import EDITIONS, check_inputs, corpus
from rules_q05 import prepare_raw, sig

ROOT = Path(__file__).resolve().parent.parent
SPLIT = ROOT / 'data/codex-src/split.json'


def main():
    check_inputs()
    old = json.load(SPLIT.open())
    fit, test = set(old['fit']), set(old['test'])
    out = {}
    for edition in ('ZL', 'IT'):
        for split in (False, True):
            key = edition + ('_split' if split else '_joined')
            prep = prepare_raw(edition, split)
            train = [[sig(x) for x in line] for line in prep['train']]
            big, tri, ctx, bctx = Counter(), Counter(), Counter(), Counter()
            for line in train:
                for b, c in zip(line, line[1:]):
                    if b and c:
                        big[b, c] += 1
                        bctx[b] += 1
                for a, b, c in zip(line, line[1:], line[2:]):
                    if a and b and c:
                        tri[a, b, c] += 1
                        ctx[b, a] += 1
            n = 676
            gain = 0.0
            count = 0
            for line in corpus(edition, 'prose').values():
                if line.sheet not in test or line.kind != 'P0':
                    continue
                items = [sig(x) for x in line.fields(split)]
                for a, b, c in zip(items, items[1:], items[2:]):
                    if not (a and b and c):
                        continue
                    pbig = (big[b, c] + .5) / (bctx[b] + n / 2)
                    n_abc = tri[a, b, c]
                    lam = n_abc / (n_abc + 10)
                    pml = n_abc / ctx[b, a] if ctx[b, a] else 0.
                    ptri = lam * pml + (1 - lam) * pbig
                    gain += math.log2(ptri) - math.log2(pbig)
                    count += 1
            out[key] = dict(triples=count, gain_bits=round(gain, 3),
                            gain_per_triple=round(gain / count, 6) if count else None)
            print(key, out[key])
    json.dump(out, (ROOT / 'data/derived/cond_info.json').open('w'), indent=1)


if __name__ == '__main__':
    main()
