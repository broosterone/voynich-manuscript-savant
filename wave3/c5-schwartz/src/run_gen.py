#!/usr/bin/env python3
"""C5: generate the final Schwartz corpora (5 seeds) + within-line shuffled control."""
import json
import sys

import numpy as np

sys.path.insert(0, 'src')
import vstats
import schwartz

ZL_LINES = '../../wave1/b1-corpus/data/tokens_zl.jsonl'
SEEDS = [20261220, 20261221, 20261222, 20261223, 20261224]


def main():
    cal = json.load(open('data/calibration.json'))
    best = cal['best']
    zl = vstats.load_tokens_jsonl(ZL_LINES)
    model = schwartz.HabitModel(zl)
    line_lengths = [len(l) for l in zl]
    n = sum(line_lengths)

    summary = []
    for seed in SEEDS:
        lines = schwartz.generate(model, n, line_lengths, seed,
                                  p_reuse=best['p_reuse'], p_copy=best['p_copy'], e=best['e'])
        words = [w for line in lines for w in line]
        types = {''.join(w) for w in words}
        summary.append({'corpus': f'GEN-{seed}', 'seed': seed, 'words': len(words),
                        'types': len(types), 'ttr': len(words) / len(types),
                        'meanlen': float(np.mean([len(w) for w in words]))})
        with open(f'data/corpora/gen_seed{seed}.txt', 'w') as f:
            for line in lines:
                f.write(' '.join(''.join(w) for w in line) + '\n')

    # within-line shuffled control (seed 1)
    rng = np.random.default_rng(1)
    lines = schwartz.generate(model, n, line_lengths, SEEDS[0],
                              p_reuse=best['p_reuse'], p_copy=best['p_copy'], e=best['e'])
    shuf = []
    for line in lines:
        order = rng.permutation(len(line))
        shuf.append([line[i] for i in order])
    with open('data/corpora/shuf_seed1.txt', 'w') as f:
        for line in shuf:
            f.write(' '.join(''.join(w) for w in line) + '\n')

    json.dump({'params': best, 'seeds': SEEDS, 'corpora': summary},
              open('data/generated_summary.json', 'w'), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
