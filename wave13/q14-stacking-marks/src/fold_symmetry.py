#!/usr/bin/env python3
"""Q14 Part B: fold-pair catalog and text-side symmetry tests.

Fold pairs of a bifolium (i, j), i < j:
  F1 = (i.v, j.r)  inner side up  (seen when opening the book at the bifolium)
  F2 = (i.r, j.v)  outer side up
Statistics per pair: dLines = |lines(a) - lines(b)|,
                     dLen   = |mean line length(a) - mean line length(b)|.
Controls: every non-conjoint pair of text pages within the same quire.
Tests: one-sided permutation (fold label reassignment), 20000 draws.
"""
import html
import json
import random
import re

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
ROOT = __file__.rsplit('/src/', 1)[0]
random.seed(20261216)


def parse_collation(html_path):
    t = open(html_path, encoding='utf-8', errors='replace').read()
    tables = re.findall(r'<table.*?</table>', t, re.S)
    rows = re.findall(r'<tr.*?</tr>', tables[4], re.S)
    quires = []
    section = None
    for row in rows[1:]:
        cells = [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c))).strip()
                 for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S)]
        if not cells:
            continue
        if re.fullmatch(r'\[?\d+\]?', cells[0]):
            q, rest = cells[0], cells[1:]
        else:
            section = cells[0]
            q = cells[1] if len(cells) > 1 else ''
            rest = cells[2:]
        bifs = []
        for c in rest:
            cc = c.replace(' ', '')
            m = re.fullmatch(r'\[?(\d+)\|\[?(\d+)\]?', cc)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                bifs.append((a, b, not cc.startswith('['), not cc.endswith(']')))
        quires.append({'section': section, 'quire': q, 'bifolia': bifs})
    return quires


def parse_pages(path):
    pages = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'^<f(\d+)([rv])(\d*)\.([^>]*)>\s*(.*)$', line)
        if not m:
            continue
        base = f'f{m.group(1)}{m.group(2)}'
        cur = pages.setdefault(base, {'lines': 0, 'words': 0, 'chars': 0})
        body = m.group(5)
        body = re.sub(r'<[^>]*>|\[[^\]]*\]|\{[^}]*\}', '', body)
        words = [w for w in re.split(r'[.\s]+', body) if w]
        cur['lines'] += 1
        cur['words'] += len(words)
        cur['chars'] += sum(1 for ch in body if ch.isalpha())
    return pages


def stats(pages, a, b):
    A, B = pages.get(a), pages.get(b)
    if not A or not B or A['lines'] == 0 or B['lines'] == 0:
        return None
    return {'dLines': abs(A['lines'] - B['lines']),
            'dLen': abs(A['chars'] / A['lines'] - B['chars'] / B['lines']),
            'lines_a': A['lines'], 'lines_b': B['lines'],
            'len_a': A['chars'] / A['lines'], 'len_b': B['chars'] / B['lines']}


def perm_test(fold_vals, ctrl_vals, n=20000):
    pool = list(fold_vals) + list(ctrl_vals)
    k = len(fold_vals)
    N = len(pool)
    S = sum(pool)
    obs = sum(ctrl_vals) / len(ctrl_vals) - sum(fold_vals) / len(fold_vals)
    cnt = 0
    for _ in range(n):
        ss = sum(random.sample(pool, k))
        d = (S - ss) / (N - k) - ss / k
        if d >= obs:
            cnt += 1
    return obs, (cnt + 1) / (n + 1)


def run(transcription, quires, exclude_quires=(), verbose=True):
    pages = parse_pages(f'{SHARED}/{transcription}')
    folds = []   # (quire, pair_type, a, b)
    for q in quires:
        if q['quire'] in exclude_quires:
            continue
        for (a, b, pa, pb) in q['bifolia']:
            if pa and pb:
                folds.append((q['quire'], 'F1', f'f{a}v', f'f{b}r'))
                folds.append((q['quire'], 'F2', f'f{a}r', f'f{b}v'))
    conj = set()
    for _, _, a, b in folds:
        conj.add(frozenset((a, b)))
    # controls within quire
    by_quire = {}
    for q in quires:
        if q['quire'] in exclude_quires:
            continue
        pgs = []
        for (a, b, pa, pb) in q['bifolia']:
            for p, present in ((a, pa), (b, pb)):
                if present:
                    for s in ('r', 'v'):
                        pg = f'f{p}{s}'
                        if pages.get(pg, {}).get('lines', 0) > 0:
                            pgs.append(pg)
        pgs = sorted(set(pgs))
        by_quire[q['quire']] = pgs
    ctrls = []
    for qn, pgs in by_quire.items():
        for i in range(len(pgs)):
            for j in range(i + 1, len(pgs)):
                if frozenset((pgs[i], pgs[j])) in conj:
                    continue
                ctrls.append((qn, pgs[i], pgs[j]))
    res = {'transcription': transcription, 'n_fold_pairs_total': len(folds)}
    for stat in ('dLines', 'dLen'):
        fv, cv = [], []
        for qn, pt, a, b in folds:
            s = stats(pages, a, b)
            if s:
                fv.append(s[stat])
        for qn, a, b in ctrls:
            s = stats(pages, a, b)
            if s:
                cv.append(s[stat])
        obs, p = perm_test(fv, cv)
        sd = (sum((x - sum(cv + fv) / len(cv + fv)) ** 2 for x in cv + fv) /
              (len(cv + fv) - 1)) ** 0.5
        mde80 = (1.6449 + 0.8416) * sd * (1 / len(fv) + 1 / len(cv)) ** 0.5
        res[stat] = {'fold_mean': sum(fv) / len(fv), 'ctrl_mean': sum(cv) / len(cv),
                     'diff_ctrl_minus_fold': obs, 'perm_p_one_sided': p,
                     'n_fold': len(fv), 'n_ctrl': len(cv), 'sd_pooled': sd,
                     'mde80': mde80,
                     'fold_median': sorted(fv)[len(fv) // 2],
                     'ctrl_median': sorted(cv)[len(cv) // 2]}
    # by pair type
    for pt in ('F1', 'F2'):
        fv = [stats(pages, a, b)['dLines'] for qn, t, a, b in folds
              if t == pt and stats(pages, a, b)]
        res[f'dLines_{pt}'] = {'n': len(fv), 'mean': sum(fv) / len(fv) if fv else None}
    if verbose:
        print(json.dumps(res, indent=2))
    return res, folds, pages


def main():
    quires = parse_collation(ROOT + '/src/singulion_openedition.html')
    out = {'collation_quires': [{'section': q['section'], 'quire': q['quire'],
                                 'bifolia': q['bifolia']} for q in quires]}
    # B1 claimed crossing pairs
    claimed = [(78, 'v', 81, 'r'), (10, 'v', 15, 'r'), (33, 'v', 40, 'r'),
               (58, 'v', 65, 'r'), (76, 'v', 83, 'r')]
    bif_map = {}
    for q in quires:
        for (a, b, pa, pb) in q['bifolia']:
            bif_map[frozenset((a, b))] = (q['quire'], pa, pb)
    b1 = []
    for a, sa, b, sb in claimed:
        key = frozenset((a, b))
        typ = 'F1' if (sa, sb) == ('v', 'r') else ('F2' if (sa, sb) == ('r', 'v') else '?')
        b1.append({'pair': f'{a}{sa}|{b}{sb}', 'conjoint': key in bif_map,
                   'quire': bif_map.get(key, (None,))[0], 'fold_type': typ})
    out['B1_claimed'] = b1
    out['B1_n_F1'] = sum(1 for x in b1 if x['fold_type'] == 'F1')
    out['B1_binomial_two_sided'] = 2 * 0.5 ** 5

    # main symmetry test on ZL
    for tr, excl in (('ZL3b-n.txt', ('14',)), ('IT2a-n.txt', ('14',)),
                     ('GC2a-n.txt', ('14',))):
        res, folds, pages = run(tr, quires, exclude_quires=excl, verbose=False)
        out[tr] = res
        if tr == 'ZL3b-n.txt':
            rows = []
            for qn, pt, a, b in folds:
                s = stats(pages, a, b)
                if s:
                    rows.append([qn, pt, a, b, s['dLines'], round(s['dLen'], 3),
                                 s['lines_a'], s['lines_b']])
            with open(ROOT + '/data/fold_pairs_ZL.csv', 'w') as f:
                f.write('quire,pair_type,a,b,dLines,dLen,lines_a,lines_b\n')
                for r in rows:
                    f.write(','.join(map(str, r)) + '\n')
    # sensitivity: exclude foldout quires 15,17,19 too
    res, _, _ = run('ZL3b-n.txt', quires, exclude_quires=('14', '15', '17', '19'),
                    verbose=False)
    out['ZL3b-n.txt_sensitivity_no_foldout_quires'] = res
    with open(ROOT + '/data/fold_symmetry_results.json', 'w') as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != 'collation_quires'}, indent=2))


if __name__ == '__main__':
    main()
