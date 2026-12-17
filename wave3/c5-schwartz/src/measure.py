#!/usr/bin/env python3
"""C5: measure S_dep, S_edge and the vocabulary tail on Voynich, controls and the Schwartz corpora."""
import json
import sys

import numpy as np

sys.path.insert(0, 'src')
import vstats

N_PERM = 999
SEEDS = [20261220, 20261221, 20261222, 20261223, 20261224]


def hapax_stats(lines):
    words = [''.join(w) for line in lines for w in line]
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    n_types = len(counts)
    sing = sum(1 for c in counts.values() if c == 1)
    doub = sum(1 for c in counts.values() if c == 2)
    trip = sum(1 for c in counts.values() if c == 3)
    return {'words': len(words), 'types': n_types,
            'singletons': sing, 'doubletons': doub, 'tripletons': trip,
            'hapax_rate': sing / n_types, 'hapax_token_share': sing / len(words)}


def main():
    corpora = {
        'ZL': vstats.load_tokens_jsonl('../../wave1/b1-corpus/data/tokens_zl.jsonl'),
        'IT': vstats.load_tokens_jsonl('../../wave1/b1-corpus/data/tokens_it.jsonl'),
        'LATIN': vstats.load_text_lines('../../wave2/e1-bounds/data/latin_pg218.txt'),
        'TIMM': vstats.load_text_lines('../../wave2/e1-bounds/data/timm_selfcitation.txt'),
        'SHUF': vstats.load_text_lines('data/corpora/shuf_seed1.txt'),
    }
    for seed in SEEDS:
        corpora[f'GEN-{seed}'] = vstats.load_text_lines(f'data/corpora/gen_seed{seed}.txt')

    out = {}
    for name, lines in corpora.items():
        rng = np.random.default_rng(20261216)
        edge = vstats.delta_test(rng, lines, 'edge', n_perm=N_PERM)
        dep = vstats.delta_test(rng, lines, 'dep', n_perm=N_PERM)
        out[name] = {'edge': edge, 'dep': dep, 'hapax': hapax_stats(lines),
                     'n_lines': len(lines)}
        h = out[name]['hapax']
        print(f"{name:14s} words={h['words']:6d} types={h['types']:5d} "
              f"edge={edge['delta']:+.4f} dep={dep['delta']:+.4f} hapax={h['hapax_rate']:.4f}", flush=True)
    json.dump(out, open('data/results.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
