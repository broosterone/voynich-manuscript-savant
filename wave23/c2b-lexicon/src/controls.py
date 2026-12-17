"""Baseline controls for the C2b calibration: random and marginal-frequency keys."""
import argparse, json, random
from pathlib import Path

import numpy as np

from common import CharLM, load_tokens, load_truth, load_truth_tokens, evaluate, token_accuracy
from lexsolver import chunk_str, NC

DATA = Path(__file__).resolve().parent.parent / 'data'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--split', default='eval')
    ap.add_argument('--seed', type=int, default=20261216)
    args = ap.parse_args()
    toks = load_tokens(DATA / f'{args.split}_cipher.txt')
    truth = load_truth(DATA / f'{args.split}_truth.txt')
    truth_tokens = load_truth_tokens(DATA / f'{args.split}_truth_tokens.json')
    flat = [t for line in toks for t in line]
    types = sorted(set(flat))
    rng = random.Random(args.seed)
    out = {}
    # random mapping
    rand = {t: rng.randrange(NC) for t in types}
    tl = [chunk_str(rand[t]) for t in flat]
    out['random'] = {'token_accuracy': token_accuracy(tl, truth_tokens),
                     'char_accuracy': evaluate(_lines(toks, tl), truth)['char_accuracy']}
    # marginal-frequency mapping: type frequency rank -> chunk prior rank
    lm_text = (DATA / 'latin_lm.txt').read_text()
    lm = CharLM(order=5); lm.train(lm_text.splitlines())
    uni = np.array([lm.uni.get(c, 0) + 0.01 for c in 'abcdefghijklmnopqrstuvwxyz']); uni /= uni.sum()
    prior = np.zeros(NC)
    prior[:26] = 0.5 * uni
    for i in range(26):
        for j in range(26):
            prior[26 + i * 26 + j] = 0.5 * uni[i] * uni[j]
    prior /= prior.sum()
    from collections import Counter
    freq = Counter(flat)
    order_types = sorted(types, key=lambda t: (-freq[t], t))
    cum = np.cumsum(prior[np.argsort(-prior)])
    order_chunks = np.argsort(-prior)
    n = len(order_types)
    marg = {}
    for r, t in enumerate(order_types):
        target = (r + 0.5) / n
        k = int(np.searchsorted(cum, target))
        k = min(k, NC - 1)
        marg[t] = int(order_chunks[k])
    tl = [chunk_str(marg[t]) for t in flat]
    out['marginal'] = {'token_accuracy': token_accuracy(tl, truth_tokens),
                       'char_accuracy': evaluate(_lines(toks, tl), truth)['char_accuracy']}
    print(json.dumps(out, indent=2))
    (DATA.parent / 'results' / f'controls_{args.split}.json').write_text(json.dumps(out, indent=2))


def _lines(toks, tl):
    out = []; pos = 0
    for line in toks:
        out.append(''.join(tl[pos:pos + len(line)])); pos += len(line)
    return out


if __name__ == '__main__':
    main()
