#!/usr/bin/env python3
"""C5: calibrate the Schwartz generator to ZL token/type ratio and mean word length."""
import json
import sys

import numpy as np

sys.path.insert(0, 'src')
import vstats
import schwartz

ZL_LINES = '../../wave1/b1-corpus/data/tokens_zl.jsonl'
TARGET_TTR = 4.7865
TARGET_LEN = 4.4788
SEEDS = [20261216, 20261217, 20261218]


def stats_of(lines):
    words = [w for line in lines for w in line]
    types = {''.join(w) for w in words}
    mean = np.mean([len(w) for w in words])
    return len(words) / len(types), float(mean)


def main():
    zl = vstats.load_tokens_jsonl(ZL_LINES)
    model = schwartz.HabitModel(zl)
    line_lengths = [len(l) for l in zl]
    n = sum(line_lengths)

    grid = []
    for p_reuse in np.arange(0.20, 0.601, 0.025):
        for e in [0.10, 0.20, 0.30, 0.40]:
            ttrs, lens = [], []
            for seed in SEEDS:
                lines = schwartz.generate(model, n, line_lengths, seed,
                                          p_reuse=float(p_reuse), p_copy=0.15, e=e)
                ttr, ml = stats_of(lines)
                ttrs.append(ttr)
                lens.append(ml)
            ttr, ml = float(np.mean(ttrs)), float(np.mean(lens))
            score = abs(np.log(ttr / TARGET_TTR)) + abs(ml - TARGET_LEN) / TARGET_LEN
            grid.append({'p_reuse': float(p_reuse), 'p_copy': 0.15, 'e': e,
                         'ttr_mean': ttr, 'len_mean': ml, 'score': float(score)})
    best = min(grid, key=lambda r: r['score'])
    out = {'target_ttr': TARGET_TTR, 'target_len': TARGET_LEN,
           'seeds_calibration': SEEDS, 'n_tokens': n,
           'best': best, 'grid': grid,
           'acceptance': {'ttr_abs': 0.10, 'len_abs': 0.05}}
    with open('data/calibration.json', 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(best))


if __name__ == '__main__':
    main()
