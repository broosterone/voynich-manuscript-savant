"""Learn a v101 -> EVA glyph equivalence table from parallel ZL/GC loci.

Method (documented in REPORT):
1. Tokenise ZL and GC at shared loci; keep alphabet-clean tokens.
2. On loci with equal clean token counts, pair tokens by index; keep pairs
   seen >= MIN_PAIR times as high-confidence 'same word' pairs.
3. Merge-aware monotone alignment of each pair (ZL glyph units vs GC chars):
   one GC char may consume 0-3 ZL glyphs. Fixed scores: 1:1 = 0,
   1:2 = -0.6, 1:3 = -1.2, 1:0 = -1.0, 0:1 = -1.0 (no learned parameters).
4. Aggregate (GC char -> consumed ZL glyph sequence) counts over pairs.
5. Table entry = top sequence, kept if support >= 60% of the char's total.
"""
import json, os, collections

DATA = os.path.join(os.path.dirname(__file__), '..', 'data')
EVA_MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']

def eva_units(tok):
    out, i = [], 0
    while i < len(tok):
        for m in EVA_MULTI:
            if tok.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(tok[i]); i += 1
    return out

SCORES = {(1,1): 0.0, (2,1): -0.6, (3,1): -1.2, (0,1): -1.0, (1,0): -1.0}

def align_merge(a, b):
    """a: ZL glyphs, b: GC chars. Return list of (zl_seq, gc_char)."""
    n, m = len(a), len(b)
    NEG = float('-inf')
    dp = [[NEG]*(m+1) for _ in range(n+1)]
    bt = [[None]*(m+1) for _ in range(n+1)]
    dp[0][0] = 0.0
    moves = [(0,1),(1,1),(2,1),(3,1),(1,0)]  # (zl consumed, gc consumed)
    for i in range(n+1):
        for j in range(m+1):
            if dp[i][j] == NEG: continue
            for da, db in moves:
                if i+da <= n and j+db <= m:
                    sc = dp[i][j] + SCORES[(da,db)]
                    if sc > dp[i+da][j+db]:
                        dp[i+da][j+db] = sc
                        bt[i+da][j+db] = (da, db)
    cols = []
    i, j = n, m
    while i > 0 or j > 0:
        da, db = bt[i][j]
        cols.append((tuple(a[i-da:i]) if da else (), b[j-1] if db else None))
        i -= da; j -= db
    cols.reverse()
    return cols

def load_clean():
    d = json.load(open(os.path.join(DATA, 'lines_all.json')))
    eva = set('abcdefghijklmnopqrstuvwxyz')
    gcalpha = set()
    for r in d['GC']:
        for t in r['tokens']:
            if '?' in t or '@' in t: continue
            gcalpha.update(t)
    gcalpha.discard(' ')
    def clean(toks, alpha):
        return [t for t in toks if t and '?' not in t and '@' not in t and all(c in alpha for c in t)]
    corpora = {k: {r['locus']: clean(r['tokens'], eva) for r in d[k]} for k in ('ZL', 'IT')}
    corpora['GC'] = {r['locus']: clean(r['tokens'], gcalpha) for r in d['GC']}
    return corpora, gcalpha

def token_pairs(zl, gc, min_pair):
    pc = collections.Counter()
    for k in zl:
        if k not in gc or not zl[k] or len(zl[k]) != len(gc[k]): continue
        for a, b in zip(zl[k], gc[k]):
            pc[(a, b)] += 1
    return {p: c for p, c in pc.items() if c >= min_pair}

def learn(pairs):
    seq = collections.Counter()
    tot = collections.Counter()
    for (ztok, gtok), c in pairs.items():
        for zlseq, gcch in align_merge(eva_units(ztok), list(gtok)):
            if gcch is None: continue
            seq[(gcch, ''.join(zlseq))] += c
            tot[gcch] += c
    table = {}
    for g in sorted(tot, key=lambda x: -tot[x]):
        ranked = sorted([(v, s) for (gg, s), v in seq.items() if gg == g], reverse=True)
        top_v, top_s = ranked[0]
        table[g] = {'eva': top_s, 'support': top_v, 'aligned': tot[g],
                    'frac': round(top_v/tot[g], 3),
                    'runners': [[s, v] for v, s in ranked[1:4]]}
    return table

def convert(tok, table):
    return ''.join(table.get(c, {}).get('eva', '') for c in tok)

def dice(a, b):
    if not a and not b: return 1.0
    if not a or not b: return 0.0
    common = sum((collections.Counter(a) & collections.Counter(b)).values())
    return 2*common/(len(a)+len(b))

def validate(corpora, table, label):
    zl, gc = corpora['ZL'], corpora['GC']
    shared = [k for k in zl if k in gc and zl[k] and gc[k]]
    exact = sum(1 for k in shared if [convert(t, table) for t in gc[k]] == zl[k])
    ds = [dice(convert(t, table), z) for k in shared for t, z in zip(gc[k], zl[k]) if z]
    print(f'{label}: shared loci {len(shared)}, exact token-list match {exact} ({exact/len(shared):.1%}), mean token Dice {sum(ds)/len(ds):.3f}')
    return {'shared': len(shared), 'exact': exact, 'exact_rate': exact/len(shared), 'dice': sum(ds)/len(ds)}

def main():
    corpora, gcalpha = load_clean()
    pairs = token_pairs(corpora['ZL'], corpora['GC'], 3)
    print('high-confidence token pairs:', len(pairs))
    table = learn(pairs)
    json.dump(table, open(os.path.join(DATA, 'v101_map_raw.json'), 'w'), indent=1)
    print(f"{'char':6} {'eva':10} {'support':>8} {'aligned':>8} {'frac':>6} runners")
    for g, t in table.items():
        print(f"{g!r:6} {t['eva']:10} {t['support']:8} {t['aligned']:8} {t['frac']:6.3f} {t['runners'][:2]}")
    # baseline: ZL vs IT raw (same alphabet family)
    zl, it = corpora['ZL'], corpora['IT']
    shared = [k for k in zl if k in it and zl[k] and it[k]]
    exact = sum(1 for k in shared if zl[k] == it[k])
    ds = [dice(a, b) for k in shared for a, b in zip(zl[k], it[k])]
    print(f'BASELINE ZL-IT: shared {len(shared)}, exact {exact} ({exact/len(shared):.1%}), mean Dice {sum(ds)/len(ds):.3f}')
    validate(corpora, table, 'GC(mapped)-ZL')
    # GC mapped vs IT
    gc, it = corpora['GC'], corpora['IT']
    shared = [k for k in gc if k in it and gc[k] and it[k]]
    exact = sum(1 for k in shared if [convert(t, table) for t in gc[k]] == it[k])
    ds = [dice(convert(t, table), z) for k in shared for t, z in zip(gc[k], it[k]) if z]
    print(f'GC(mapped)-IT: shared {len(shared)}, exact {exact} ({exact/len(shared):.1%}), mean Dice {sum(ds)/len(ds):.3f}')

if __name__ == '__main__':
    main()
