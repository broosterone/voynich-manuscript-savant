"""B7 paragraph analysis: pre-registered statistics on ZL and IT.

See ../PRE-REGISTRATION.md for the fixed definitions and decision rules.
"""
import json
import collections
import math
from pathlib import Path

import numpy as np
from scipy import stats as sps

DATA = Path(__file__).resolve().parent.parent / 'data'
SEED = 20261216
B = 1000
SECTIONS = ['herbal', 'pharmaceutical', 'astronomical', 'biological', 'text-only', 'other']


# ---------- basic statistics ----------

def tvd(ca, cb):
    na, nb = sum(ca.values()), sum(cb.values())
    if not na or not nb:
        return float('nan')
    return 0.5 * sum(abs(ca.get(k, 0) / na - cb.get(k, 0) / nb) for k in set(ca) | set(cb))


def tvd_detail(ca, cb, topn=12):
    na, nb = sum(ca.values()), sum(cb.values())
    rows = []
    for k in set(ca) | set(cb):
        rows.append((0.5 * abs(ca.get(k, 0) / na - cb.get(k, 0) / nb),
                     k, ca.get(k, 0), cb.get(k, 0)))
    rows.sort(reverse=True)
    return [{'word': k, 'contrib': c, 'n_a': a, 'n_b': b} for c, k, a, b in rows[:topn]]


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values()) if n else float('nan')


def gallows(w):
    return bool(w) and w[0] in 'ptkf'


def odds_ratio(init, cont):
    a = sum(1 for w in init if gallows(w)); b = len(init) - a
    c = sum(1 for w in cont if gallows(w)); d = len(cont) - c
    aa, bb, cc, dd = a, b, c, d
    if min(a, b, c, d) == 0:
        a, b, c, d = a + .5, b + .5, c + .5, d + .5
    return (a * d) / (b * c), aa, bb, cc, dd


def jaccard_top(ca, cb, k=10):
    ta = [w for w, _ in sorted(ca.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
    tb = [w for w, _ in sorted(cb.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
    sa, sb = set(ta), set(tb)
    return len(sa & sb) / len(sa | sb), ta, tb


def first_letter_tvd(init, cont):
    ca = collections.Counter(w[0] for w in init)
    cb = collections.Counter(w[0] for w in cont)
    return tvd(ca, cb)


# ---------- page pools and shuffles ----------

def page_pools(paras):
    pages = collections.OrderedDict()
    for p in paras:
        pages.setdefault(p['page'], []).append(p)
    pools = []
    for page, ps in pages.items():
        lines = [ln for p in ps for ln in p['lines']]
        lengths = [p['n_lines'] for p in ps]
        assert sum(lengths) == len(lines)
        pools.append({'page': page, 'lines': lines, 'lengths': lengths,
                      'section': ps[0]['section']})
    return pools


def partition_stats(lines, bounds):
    """Counters for initial, cont_init, final, nonfinal_finals."""
    init, cont, fin, nonfin = (collections.Counter() for _ in range(4))
    for s, e in zip(bounds[:-1], bounds[1:]):
        block = lines[s:e]
        for ln in block:
            if ln:
                init[ln[0]] += 1
                break
        for ln in block[1:]:
            if ln:
                cont[ln[0]] += 1
        for ln in reversed(block):
            if ln:
                fin[ln[-1]] += 1
                break
        for ln in block[:-1]:
            if ln:
                nonfin[ln[-1]] += 1
    return init, cont, fin, nonfin


def all_stats(lines, lengths, total):
    bounds = [0]
    for L in lengths:
        bounds.append(bounds[-1] + L)
    init, cont, fin, nonfin = partition_stats(lines, bounds)
    rest = total.copy()
    for w, c in init.items():
        rest[w] -= c
        if rest[w] == 0:
            del rest[w]
    orv, *_ = odds_ratio(list(init.elements()), list(cont.elements()))
    jac, _, _ = jaccard_top(init, fin)
    return {
        'S1': tvd(init, cont),
        'S1b': tvd(init, rest),
        'S3': tvd(fin, nonfin),
        'OR': orv,
        'jaccard': jac,
        'fl_tvd': first_letter_tvd(list(init.elements()), list(cont.elements())),
        'init': init, 'cont': cont, 'fin': fin, 'nonfin': nonfin, 'rest': rest,
    }


def run_null_pooled(pools, mode, rng, Bn=B):
    keys = ['S1', 'S1b', 'S3', 'OR', 'jaccard', 'fl_tvd']
    res = {k: [] for k in keys}
    for _ in range(Bn):
        init, cont, fin, nonfin = (collections.Counter() for _ in range(4))
        for pool in pools:
            lines, k, n = pool['lines'], len(pool['lengths']), len(pool['lines'])
            if mode == 'free':
                if k == 1:
                    lengths = [n]
                else:
                    cuts = np.sort(rng.choice(np.arange(1, n), size=k - 1, replace=False))
                    lengths = np.diff(np.concatenate(([0], cuts, [n]))).tolist()
            else:
                lengths = list(rng.permutation(pool['lengths']))
            i2, c2, f2, nf2 = partition_stats(lines, [0] + list(np.cumsum(lengths)))
            init.update(i2); cont.update(c2); fin.update(f2); nonfin.update(nf2)
        res['S1'].append(tvd(init, cont))
        res['S3'].append(tvd(fin, nonfin))
        res['OR'].append(odds_ratio(list(init.elements()), list(cont.elements()))[0])
        res['jaccard'].append(jaccard_top(init, fin)[0])
        res['fl_tvd'].append(first_letter_tvd(list(init.elements()), list(cont.elements())))
        rest = TOTAL['all'].copy()
        for w, c in init.items():
            rest[w] -= c
            if rest[w] == 0:
                del rest[w]
        res['S1b'].append(tvd(init, rest))
    return res


def p_greater(null, obs):
    return (1 + sum(1 for x in null if x >= obs)) / (1 + len(null))


def p_less(null, obs):
    return (1 + sum(1 for x in null if x <= obs)) / (1 + len(null))


def p_two(null, obs):
    return min(1.0, 2 * min(p_greater(null, obs), p_less(null, obs)))


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, prev = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


# ---------- driver ----------

def analyze(tp):
    global TOTAL
    paras = [json.loads(l) for l in open(DATA / f'paragraphs_{tp.lower()}.jsonl')]
    pools = page_pools(paras)
    all_words = collections.Counter(w for p in paras for w in p['words'])
    TOTAL = {'all': all_words}

    # observed
    lines_all = [ln for p in pools for ln in p['lines']]
    lengths_all = [L for p in pools for L in p['lengths']]
    obs = all_stats(lines_all, lengths_all, all_words)
    obs_or, a, b, c, d = odds_ratio(list(obs['init'].elements()), list(obs['cont'].elements()))

    rng = np.random.default_rng(SEED)
    null_free = run_null_pooled(pools, 'free', rng)
    rng2 = np.random.default_rng(SEED + 1)
    null_len = run_null_pooled(pools, 'lengths', rng2)

    def q(null, level):
        return float(np.quantile(null, level))

    summary = {
        'tp': tp,
        'n_paragraphs': len(paras),
        'n_initial': sum(obs['init'].values()),
        'n_cont_init': sum(obs['cont'].values()),
        'n_final': sum(obs['fin'].values()),
        'n_nonfinal_finals': sum(obs['nonfin'].values()),
        'n_words': sum(all_words.values()),
        'vocab_all': len(all_words),
        'vocab_initial': len(obs['init']),
        'vocab_final': len(obs['fin']),
        'entropy_initial': entropy(obs['init']),
        'entropy_cont_init': entropy(obs['cont']),
        'entropy_all': entropy(all_words),
        'S1': obs['S1'], 'S1_null_free_mean': float(np.mean(null_free['S1'])),
        'S1_null_free_q95': q(null_free['S1'], .95), 'S1_null_free_q99': q(null_free['S1'], .99),
        'S1_null_free_max': float(np.max(null_free['S1'])),
        'p_S1': p_greater(null_free['S1'], obs['S1']),
        'S1_null_len_mean': float(np.mean(null_len['S1'])),
        'S1_null_len_q95': q(null_len['S1'], .95),
        'p_S1_len': p_greater(null_len['S1'], obs['S1']),
        'S1b': obs['S1b'], 'S1b_null_free_mean': float(np.mean(null_free['S1b'])),
        'S1b_null_free_q95': q(null_free['S1b'], .95),
        'p_S1b': p_greater(null_free['S1b'], obs['S1b']),
        'S3': obs['S3'], 'S3_null_free_mean': float(np.mean(null_free['S3'])),
        'S3_null_free_q95': q(null_free['S3'], .95), 'S3_null_free_q99': q(null_free['S3'], .99),
        'p_S3': p_greater(null_free['S3'], obs['S3']),
        'OR': obs_or, 'OR_table': {'init_gallows': a, 'init_other': b,
                                   'cont_gallows': c, 'cont_other': d},
        'OR_null_free_mean': float(np.mean(null_free['OR'])),
        'OR_null_free_q95': q(null_free['OR'], .95),
        'p_OR_greater': p_greater(null_free['OR'], obs_or),
        'p_OR_less': p_less(null_free['OR'], obs_or),
        'jaccard': obs['jaccard'],
        'jaccard_null_free_mean': float(np.mean(null_free['jaccard'])),
        'jaccard_null_free_q025': q(null_free['jaccard'], .025),
        'jaccard_null_free_q975': q(null_free['jaccard'], .975),
        'p_jaccard_two': p_two(null_free['jaccard'], obs['jaccard']),
        'fl_tvd': obs['fl_tvd'], 'fl_tvd_null_free_mean': float(np.mean(null_free['fl_tvd'])),
        'fl_tvd_null_free_q95': q(null_free['fl_tvd'], .95),
        'p_fl_tvd': p_greater(null_free['fl_tvd'], obs['fl_tvd']),
    }
    summary['holm'] = holm({'S1': summary['p_S1'], 'OR': summary['p_OR_greater'],
                           'S3': summary['p_S3'], 'jaccard': summary['p_jaccard_two']})

    # null quantile tables
    with open(DATA / f'null_quantiles_{tp.lower()}.csv', 'w') as fh:
        fh.write('stat,mean,q05,q25,q50,q75,q95,q99,max\n')
        for k in ['S1', 'S1b', 'S3', 'OR', 'jaccard', 'fl_tvd']:
            arr = np.array(null_free[k])
            fh.write(f"{k},{arr.mean():.6f}," + ','.join(f'{v:.6f}' for v in np.quantile(arr, [.05, .25, .5, .75, .95, .99])) + f',{arr.max():.6f}\n')

    # top initial / final words
    N_init = sum(obs['init'].values()); N_all = sum(all_words.values())
    N_fin = sum(obs['fin'].values())
    with open(DATA / f'top_words_{tp.lower()}.csv', 'w') as fh:
        fh.write('position,rank,word,count,n_position,share_position,share_all,enrichment\n')
        for label, cnt, N in [('initial', obs['init'], N_init), ('final', obs['fin'], N_fin)]:
            for r, (w, c) in enumerate(sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:25], 1):
                fh.write(f'{label},{r},{w},{c},{N},{c/N:.4f},{all_words[w]/N_all:.4f},{(c/N)/(all_words[w]/N_all):.2f}\n')

    # TVD contributions and jaccard lists
    detail = {
        'S1_top': tvd_detail(obs['init'], obs['cont']),
        'S3_top': tvd_detail(obs['fin'], obs['nonfin']),
        'top_initial': sorted(obs['init'].items(), key=lambda kv: (-kv[1], kv[0]))[:10],
        'top_final': sorted(obs['fin'].items(), key=lambda kv: (-kv[1], kv[0]))[:10],
    }
    with open(DATA / f'detail_{tp.lower()}.json', 'w') as fh:
        json.dump(detail, fh, indent=1)

    # sections (descriptive; 200 shuffles each)
    sections = {}
    for sec in SECTIONS:
        sub = [p for p in pools if p['section'] == sec]
        if not sub:
            continue
        lines = [ln for p in sub for ln in p['lines']]
        lengths = [L for p in sub for L in p['lengths']]
        st = all_stats(lines, lengths, all_words)
        rngs = np.random.default_rng(SEED + 7)
        vals = []
        for _ in range(200):
            init, cont = collections.Counter(), collections.Counter()
            for pool in sub:
                k, n = len(pool['lengths']), len(pool['lines'])
                cuts = np.sort(rngs.choice(np.arange(1, n), size=k - 1, replace=False)) if k > 1 else np.array([], dtype=int)
                for s, e in zip(np.concatenate(([0], cuts)), np.concatenate((cuts, [n]))):
                    block = pool['lines'][s:e]
                    for ln in block:
                        if ln:
                            init[ln[0]] += 1
                            break
                    for ln in block[1:]:
                        if ln:
                            cont[ln[0]] += 1
            vals.append(tvd(init, cont))
        sections[sec] = {'n_paragraphs': len([p for p in paras if p['section'] == sec]),
                         'mean_lines': float(np.mean(lengths)),
                         'S1': st['S1'], 'S1_null_mean': float(np.mean(vals)),
                         'S1_null_q95': float(np.quantile(vals, .95))}
    summary['sections'] = sections

    # languages
    langs = {}
    for lg in ['A', 'B', '?']:
        ps = [p for p in paras if p['lang'] == lg]
        if not ps:
            continue
        pools_l = page_pools(ps)
        lines = [ln for p in pools_l for ln in p['lines']]
        lengths = [L for p in pools_l for L in p['lengths']]
        st = all_stats(lines, lengths, all_words)
        langs[lg] = {'n_paragraphs': len(ps), 'mean_lines': float(np.mean(lengths)),
                     'mean_words': float(np.mean([p['n_words'] for p in ps])),
                     'S1': st['S1'], 'OR': odds_ratio(list(st['init'].elements()), list(st['cont'].elements()))[0]}
    summary['languages'] = langs

    # lengths
    nlines = np.array([p['n_lines'] for p in paras]); nwords = np.array([p['n_words'] for p in paras])
    summary['lengths'] = {
        'lines_mean': float(nlines.mean()), 'lines_sd': float(nlines.std(ddof=1)),
        'lines_cv': float(nlines.std(ddof=1) / nlines.mean()),
        'lines_median': float(np.median(nlines)),
        'lines_q1': float(np.quantile(nlines, .25)), 'lines_q3': float(np.quantile(nlines, .75)),
        'lines_max': int(nlines.max()), 'lines_min': int(nlines.min()),
        'words_mean': float(nwords.mean()), 'words_sd': float(nwords.std(ddof=1)),
        'words_cv': float(nwords.std(ddof=1) / nwords.mean()),
        'words_median': float(np.median(nwords)),
        'words_q1': float(np.quantile(nwords, .25)), 'words_q3': float(np.quantile(nwords, .75)),
        'words_max': int(nwords.max()), 'words_min': int(nwords.min()),
        'frac_1line': float((nlines == 1).mean()), 'frac_2line': float((nlines == 2).mean()),
        'frac_ge10': float((nlines >= 10).mean()),
    }
    return summary, np.array(null_free['S1']), np.array(null_free['S3'])


if __name__ == '__main__':
    out = {}
    for tp in ['ZL', 'IT']:
        s, nS1, nS3 = analyze(tp)
        out[tp] = s
        np.save(DATA / f'null_S1_{tp.lower()}.npy', nS1)
        np.save(DATA / f'null_S3_{tp.lower()}.npy', nS3)
    with open(DATA / 'analysis_summary.json', 'w') as fh:
        json.dump(out, fh, indent=1)
    # ZL / IT agreement
    zl = [json.loads(l) for l in open(DATA / 'paragraphs_zl.jsonl')]
    it = [json.loads(l) for l in open(DATA / 'paragraphs_it.jsonl')]
    mz = {(p['page'], p['start']): p for p in zl}
    mi = {(p['page'], p['start']): p for p in it}
    keys = sorted(set(mz) & set(mi))
    wz = [mz[k]['n_words'] for k in keys]; wi = [mi[k]['n_words'] for k in keys]
    lz = [mz[k]['n_lines'] for k in keys]; li = [mi[k]['n_lines'] for k in keys]
    rho_w = sps.spearmanr(wz, wi)
    rho_l = sps.spearmanr(lz, li)
    agree = {
        'matched_by_start_locus': len(keys),
        'zl_paragraphs': len(zl), 'it_paragraphs': len(it),
        'zl_only': len(set(mz) - set(mi)), 'it_only': len(set(mi) - set(mz)),
        'spearman_words': float(rho_w.statistic), 'spearman_words_p': float(rho_w.pvalue),
        'spearman_lines': float(rho_l.statistic), 'spearman_lines_p': float(rho_l.pvalue),
        'mean_abs_diff_words': float(np.mean(np.abs(np.array(wz) - np.array(wi)))),
        'mean_words_matched': float(np.mean(wz)),
        'mean_abs_diff_lines': float(np.mean(np.abs(np.array(lz) - np.array(li)))),
        'same_line_count': float(np.mean(np.array(lz) == np.array(li))),
    }
    with open(DATA / 'zl_it_agreement.json', 'w') as fh:
        json.dump(agree, fh, indent=1)
    print(json.dumps(agree, indent=1))
