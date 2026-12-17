#!/usr/bin/env python3
"""Basic ZL/IT counts for calibration targets (TTR, mean glyph length)."""
import sys, json
sys.path.insert(0, 'src')
from vstats import load_tokens_jsonl, count_words

for name in ['zl', 'it']:
    path = f'../../wave1/b1-corpus/data/tokens_{name}.jsonl'
    lines = load_tokens_jsonl(path)
    words = [w for line in lines for w in line]
    flat = [''.join(w) for w in words]
    types = set(flat)
    lens = [len(w) for w in words]
    mean = sum(lens)/len(lens)
    print(json.dumps({
        'corpus': name, 'words': len(flat), 'types': len(types),
        'token_type_ratio': len(flat)/len(types),
        'mean_glyph_len': mean,
        'lines': len(lines),
        'line_lengths_head': [len(l) for l in lines[:12]],
        'len_hist': {k: lens.count(k) for k in sorted(set(lens))},
    }))
