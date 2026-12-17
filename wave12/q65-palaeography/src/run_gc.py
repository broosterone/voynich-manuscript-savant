"""Q65 v101 (Glen Claston) letterform inventory and exploratory mapping.

Run: python3 src/run_gc.py
Outputs: data/gc_inventory.json
Pre-registered as descriptive (H3) with an exploratory mapping control.
"""
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from ivtff_q65 import parse_lines, tokenize_events  # noqa: E402
from align_q65 import eva_glyphs, nw_glyphs  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
OUT = os.path.join(BASE, 'data')

GC = os.path.join(DATA, 'GC2a-n.txt')
ZL = os.path.join(DATA, 'ZL3b-n.txt')


def index_lines(lines):
    idx = {}
    for ln in lines:
        idx.setdefault((ln['page'], ln['line']), ln)
    return idx


def tokens_of(ln, keep_alpha_only=False):
    out = []
    for t in tokenize_events(ln['body']):
        s = t['text']
        if not s:
            continue
        if keep_alpha_only and not (s.isalpha() and s.islower()):
            continue
        out.append(s)
    return out


def entropy(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values()) if n else 0.0


def main():
    _, gc_lines = parse_lines(GC)
    _, zl_lines = parse_lines(ZL)
    gi, zi = index_lines(gc_lines), index_lines(zl_lines)

    gc_syms = Counter()
    gc_tokens = 0
    gc_token_lens = []
    for ln in gc_lines:
        for s in tokens_of(ln):
            gc_tokens += 1
            gc_token_lens.append(len(s))
            gc_syms.update(s)

    # EVA comparison on lines shared with ZL
    keys = sorted(set(gi) & set(zi))
    eva_syms = Counter()
    eva_tokens = 0
    eva_token_lens = []
    for k in keys:
        for s in tokens_of(zi[k], keep_alpha_only=True):
            eva_tokens += 1
            eva_token_lens.append(len(eva_glyphs(s)))
            eva_syms.update(eva_glyphs(s))

    H = {'gc_symbols': len(gc_syms), 'gc_total': sum(gc_syms.values()),
         'gc_entropy_bits': entropy(gc_syms),
         'gc_top20_share': sum(c for _, c in gc_syms.most_common(20)) / sum(gc_syms.values()),
         'gc_singletons': sum(1 for c in gc_syms.values() if c == 1),
         'gc_tokens': gc_tokens,
         'gc_symbols_per_token': sum(gc_token_lens) / len(gc_token_lens),
         'eva_glyphs': len(eva_syms), 'eva_total': sum(eva_syms.values()),
         'eva_entropy_bits': entropy(eva_syms),
         'eva_tokens_same_lines': eva_tokens,
         'eva_glyphs_per_token': sum(eva_token_lens) / len(eva_token_lens),
         'matched_lines': len(keys),
         'symbols_per_eva_glyph': (sum(gc_token_lens) / len(gc_token_lens)) /
                                  (sum(eva_token_lens) / len(eva_token_lens))}
    H['gc_alphabet_over_eva'] = H['gc_symbols'] / H['eva_glyphs']

    # ---------- exploratory mapping ----------
    pairs = []
    for k in keys:
        gt = tokens_of(gi[k])
        zt = tokens_of(zi[k], keep_alpha_only=True)
        if len(gt) != len(zt):
            continue
        for gw, ew in zip(gt, zt):
            eg = eva_glyphs(ew)
            if not gw or not eg:
                continue
            ops = nw_glyphs(list(gw), eg)
            for op, x, y in ops:
                if op == 'M' and x is not None and y is not None:
                    pairs.append((x, y))

    def majority_stats(plist):
        table = defaultdict(Counter)
        for x, y in plist:
            table[x][y] += 1
        shares, weights = [], []
        for x, cnt in table.items():
            tot = sum(cnt.values())
            if tot >= 20:
                shares.append(cnt.most_common(1)[0][1] / tot)
                weights.append(tot)
        if not shares:
            return None
        w = sum(weights)
        return {'n_symbols': len(shares),
                'weighted_majority_share': sum(s * wgt for s, wgt in zip(shares, weights)) / w,
                'unweighted_majority_share': sum(shares) / len(shares)}

    real = majority_stats(pairs)

    # shuffled control: pair a GC word with a ZL word of a different page
    random.seed(0)
    by_page = defaultdict(list)
    for k in keys:
        gt = tokens_of(gi[k])
        zt = tokens_of(zi[k], keep_alpha_only=True)
        if len(gt) != len(zt):
            continue
        for gw, ew in zip(gt, zt):
            by_page[k[0]].append((gw, ew))
    pages = sorted(by_page)
    sh_pairs = []
    for k in keys:
        gt = tokens_of(gi[k])
        zt = tokens_of(zi[k], keep_alpha_only=True)
        if len(gt) != len(zt):
            continue
        for gw, ew in zip(gt, zt):
            other = random.choice(pages)
            if other == k[0]:
                continue
            gw2, _ = random.choice(by_page[other])
            eg = eva_glyphs(ew)
            if not gw2 or not eg:
                continue
            ops = nw_glyphs(list(gw2), eg)
            for op, x, y in ops:
                if op == 'M' and x is not None and y is not None:
                    sh_pairs.append((x, y))
    shuffled = majority_stats(sh_pairs)

    table = defaultdict(Counter)
    for x, y in pairs:
        table[x][y] += 1
    variants = defaultdict(list)
    for x, cnt in table.items():
        tot = sum(cnt.values())
        for y, c in cnt.items():
            if c / tot >= 0.05:
                variants[y].append((x, round(c / tot, 3), tot))
    variants = {y: sorted(v, key=lambda z: -z[2])
                for y, v in sorted(variants.items())}
    nvar = [len(v) for v in variants.values()]

    out = {'inventory': H,
           'mapping_real': real,
           'variants_per_eva': variants,
           'variants_per_eva_n': {y: len(v) for y, v in variants.items()},
           'median_variants_per_eva': sorted(nvar)[len(nvar) // 2] if nvar else None,
           'mapping_shuffled': shuffled,
           'mapping_interpretable': bool(
               real and shuffled and
               real['weighted_majority_share'] > shuffled['weighted_majority_share'] + 0.1),
           'n_mapped_pairs': len(pairs)}
    with open(os.path.join(OUT, 'gc_inventory.json'), 'w') as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
