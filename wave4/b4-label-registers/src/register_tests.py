"""B4 label registers: pre-registered overlap and repetition tests.

Q1: is token overlap across register cells LOWER than chance?
Q2: do repeated labels occur WITHIN a register MORE than chance?

Null: within each section, permute register-cell labels among that
section's label occurrences (cell sizes and section multisets fixed).
10,000 permutations, seed 20261216. See PRE-REGISTRATION.md.

Run: python3 src/register_tests.py
"""

import csv
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

from build_registers import named_register

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
SEED = 20261216
B = 10000
SECTIONS4 = ('herbal', 'astronomical', 'balneological', 'pharmaceutical')

SECTION_OF_REGISTER = {
    'star': 'astronomical', 'zodiac': 'astronomical', 'astro-other': 'astronomical',
    'baigneuse': 'balneological', 'baln-other': 'balneological',
    'herbal': 'herbal',
    'pharma-fig': 'pharmaceutical', 'pharma-cont': 'pharmaceutical',
    'pharma': 'pharmaceutical',
}

PRIMARY = {'star', 'baigneuse', 'herbal', 'pharma'}
SECONDARY = {'star', 'zodiac', 'astro-other', 'baigneuse', 'baln-other',
             'herbal', 'pharma-fig', 'pharma-cont'}


def load_rows():
    with open(os.path.join(DATA, 'label_occurrences.csv')) as fh:
        return list(csv.DictReader(fh))


def make_cells(rows, taxonomy='primary', section_key='section_range'):
    """Return (tokens, cells, cell_section, pages, kept_rows)."""
    allowed = PRIMARY if taxonomy == 'primary' else SECONDARY
    toks, cells, pages, kept = [], [], [], []
    cell_section = {}
    for r in rows:
        sec = r[section_key]
        reg = named_register(sec, r['qual'])
        r = dict(r, register=reg, section_used=sec)
        if reg not in allowed or sec not in SECTIONS4:
            continue
        cell = f"{reg}|{r['mode']}"
        cell_section[cell] = SECTION_OF_REGISTER[reg]
        toks.append(r['token'])
        cells.append(cell)
        pages.append(r['page'])
        kept.append(r)
    return toks, cells, cell_section, pages, kept


def counts_matrix(tokens, cells):
    m = defaultdict(Counter)
    for t, c in zip(tokens, cells):
        m[t][c] += 1
    return m


def stats(tokens, cells, cell_section, pages):
    m = counts_matrix(tokens, cells)
    cell_names = sorted(set(cells))
    o_all = o_within = o_types = 0
    for t, cc in m.items():
        names = [c for c in cell_names if cc.get(c)]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                ci, cj = names[i], names[j]
                mn = min(cc[ci], cc[cj])
                o_all += mn
                if cell_section[ci] == cell_section[cj]:
                    o_within += mn
                o_types += 1
    w = 0
    for t, cc in m.items():
        for c, n in cc.items():
            w += n * (n - 1) // 2
    # cross-page repeat pairs
    pc = defaultdict(Counter)
    for t, c, p in zip(tokens, cells, pages):
        pc[(t, c)][p] += 1
    w_pages = 0
    for (t, c), pcount in pc.items():
        n = sum(pcount.values())
        same_page = sum(v * (v - 1) // 2 for v in pcount.values())
        w_pages += n * (n - 1) // 2 - same_page
    return {'O_all': o_all, 'O_within': o_within, 'O_T': o_types, 'W': w,
            'W_pages': w_pages, 'W_same_page': w - w_pages}


def permute_labels(cells, sections, rng):
    out = list(cells)
    by_sec = defaultdict(list)
    for i, s in enumerate(sections):
        by_sec[s].append(i)
    for s, idx in by_sec.items():
        labels = [cells[i] for i in idx]
        perm = rng.permutation(len(labels))
        for k, i in enumerate(idx):
            out[i] = labels[perm[k]]
    return out


def permute_labels_within_page(cells, pages, rng):
    """Post-hoc stricter null: permute cell labels within each page."""
    out = list(cells)
    by_page = defaultdict(list)
    for i, p in enumerate(pages):
        by_page[p].append(i)
    for p, idx in by_page.items():
        labels = [cells[i] for i in idx]
        perm = rng.permutation(len(labels))
        for k, i in enumerate(idx):
            out[i] = labels[perm[k]]
    return out


def run_test(tokens, cells, pages, cell_section, stats_keys, seed=SEED, B=B,
             null_scheme='section'):
    sections = [cell_section[c] for c in cells]
    obs = stats(tokens, cells, cell_section, pages)
    rng = np.random.default_rng(seed)
    null = defaultdict(list)
    for _ in range(B):
        if null_scheme == 'section':
            pc = permute_labels(cells, sections, rng)
        else:
            pc = permute_labels_within_page(cells, pages, rng)
        s = stats(tokens, pc, cell_section, pages)
        for k in stats_keys:
            null[k].append(s[k])
    res = {}
    for k in stats_keys:
        arr = np.array(null[k])
        o = obs[k]
        res[k] = {
            'obs': int(o),
            'null_mean': float(arr.mean()),
            'null_sd': float(arr.std(ddof=1)),
            'pct_2_5': float(np.percentile(arr, 2.5)),
            'pct_97_5': float(np.percentile(arr, 97.5)),
            'p_low': float((1 + (arr <= o).sum()) / (1 + B)),
            'p_high': float((1 + (arr >= o).sum()) / (1 + B)),
            'B': B,
        }
    return res


def describe(tokens, cells):
    out = []
    for c in sorted(set(cells)):
        tt = [t for t, cc in zip(tokens, cells) if cc == c]
        out.append({'cell': c, 'tokens': len(tt), 'types': len(set(tt))})
    return out


def overlap_matrix(tokens, cells):
    m = counts_matrix(tokens, cells)
    names = sorted(set(cells))
    mat = {a: {b: 0 for b in names} for a in names}
    for t, cc in m.items():
        present = [c for c in names if cc.get(c)]
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                a, b = present[i], present[j]
                v = min(cc[a], cc[b])
                mat[a][b] += v
                mat[b][a] += v
    return names, mat


def within_section_overlap(tokens, cells, cell_section):
    """Descriptive: alone-vs-inline shared types per section."""
    m = counts_matrix(tokens, cells)
    out = []
    secs = sorted(set(cell_section.values()))
    for s in secs:
        names = [c for c in sorted(set(cells)) if cell_section[c] == s]
        if len(names) < 2:
            continue
        shared = []
        multi = 0
        for t, cc in m.items():
            present = [c for c in names if cc.get(c)]
            if len(present) >= 2:
                shared.append(t)
                multi += min(cc[c] for c in present)
        out.append({'section': s, 'shared_types': len(shared), 'shared_multiset': multi,
                    'types_detail': ' '.join(sorted(shared))})
    return out


def repeat_profile(tokens, cells, pages):
    m = defaultdict(Counter)
    for t, c in zip(tokens, cells):
        m[t][c] += 1
    rows = []
    for t, cc in m.items():
        n = sum(cc.values())
        if n < 2:
            continue
        same = sum(v * (v - 1) // 2 for v in cc.values())
        total = n * (n - 1) // 2
        rows.append({
            'token': t, 'occurrences': n,
            'cells': ';'.join(f'{c}:{v}' for c, v in sorted(cc.items())),
            'distinct_cells': len(cc),
            'same_cell_pairs': same, 'total_pairs': total,
            'cross_cell_pairs': total - same,
        })
    rows.sort(key=lambda r: (-r['occurrences'], r['token']))
    return rows


def main():
    rows = load_rows()
    results = {}
    for tr in ['ZL', 'IT']:
        sub = [r for r in rows if r['transcription'] == tr]
        toks, cells, cs, pages, kept = make_cells(sub, 'primary')
        results[f'{tr}|primary'] = run_test(
            toks, cells, pages, cs,
            ['O_within', 'O_all', 'O_T', 'W', 'W_pages'])
        with open(os.path.join(DATA, f'register_type_counts_{tr}.csv'), 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=['cell', 'tokens', 'types'])
            w.writeheader(); w.writerows(describe(toks, cells))
        names, mat = overlap_matrix(toks, cells)
        with open(os.path.join(DATA, f'overlap_matrix_{tr}.csv'), 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['cell'] + names)
            for a in names:
                w.writerow([a] + [mat[a][b] for b in names])
        comp = within_section_overlap(toks, cells, cs)
        with open(os.path.join(DATA, f'within_section_overlap_{tr}.csv'), 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=['section', 'shared_types', 'shared_multiset', 'types_detail'])
            w.writeheader(); w.writerows(comp)
        rp = repeat_profile(toks, cells, pages)
        with open(os.path.join(DATA, f'repeat_profile_{tr}.csv'), 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rp[0].keys()))
            w.writeheader(); w.writerows(rp)

        variants = {}
        def add(name, rows_v, taxonomy='primary', section_key='section_range',
                stats_keys=('O_within', 'O_all', 'W'), null_scheme='section'):
            toks_v, cells_v, cs_v, pages_v, _ = make_cells(rows_v, taxonomy, section_key)
            if not toks_v:
                return
            variants[name] = run_test(toks_v, cells_v, pages_v, cs_v, list(stats_keys),
                                      null_scheme=null_scheme)
        add('S2_multichar', [r for r in sub if len(r['token']) > 1])
        add('S3_no_qmark', [r for r in sub if '?' not in r['token']])
        add('S4_no_diagram_pages', [r for r in sub if r['page'] not in ('f49v', 'f57v', 'f66r', 'f69r')])
        add('S5_strict_b3', [r for r in sub if r['prefix'] in ('@', '+', '*', '=')])
        # S6: comment-based section map. The IT file carries almost no page
        # comments, so the ZL comment map is applied to IT pages by page id
        # (same approach as b5).
        comment_map = {r['page']: r['section_comment'] for r in rows
                       if r['transcription'] == 'ZL'
                       and r['section_comment'] in SECTIONS4}
        sub_c = [dict(r, section_comment=comment_map.get(r['page'], r['section_comment']))
                 for r in sub]
        add('S6_comment_sections', sub_c, section_key='section_comment')
        add('S8_secondary_taxonomy', sub, taxonomy='secondary')
        # POST-HOC (added after seeing the primary result, exploratory only):
        # stricter null that permutes cell labels within each page, so that
        # same-page repetition cannot create the effect.
        add('POSTHOC_page_null', sub, null_scheme='page')
        results[f'{tr}|sensitivities'] = variants
    with open(os.path.join(DATA, 'test_results.json'), 'w') as fh:
        json.dump(results, fh, indent=2)

    with open(os.path.join(DATA, 'test_results.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['transcription', 'analysis', 'variant', 'statistic', 'obs',
                    'null_mean', 'null_sd', 'pct_2_5', 'pct_97_5', 'p_low', 'p_high'])
        for key, val in results.items():
            tr, ana = key.split('|')
            if ana == 'primary':
                for stat, st in val.items():
                    w.writerow([tr, ana, 'primary', stat, st['obs'], round(st['null_mean'], 3),
                                round(st['null_sd'], 3), st['pct_2_5'], st['pct_97_5'],
                                st['p_low'], st['p_high']])
            else:
                for name, vv in val.items():
                    for stat, st in vv.items():
                        w.writerow([tr, ana, name, stat, st['obs'], round(st['null_mean'], 3),
                                    round(st['null_sd'], 3), st['pct_2_5'], st['pct_97_5'],
                                    st['p_low'], st['p_high']])
    out = {k: {kk: (v['obs'], round(v['null_mean'], 2), v['p_low'], v['p_high'])
                for kk, v in vv.items()} for k, vv in results.items()
           if k.endswith('primary')}
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
