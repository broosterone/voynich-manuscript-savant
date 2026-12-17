"""Q65 main analysis: cross-transcription loci ZL vs IT.

Run: python3 src/run_loci.py
Outputs: data/loci_summary.json, data/substitutions.csv,
         data/locus_events.jsonl, data/split_half.json, data/injection.json,
         data/register.json, data/h4_ranking.json
Pre-registered in PRE-REGISTRATION.md.
"""
import json
import os
import random
import sys

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(__file__))
from ivtff_q65 import parse_lines, tokenize_events  # noqa: E402
from align_q65 import eva_glyphs, nw_tokens, nw_glyphs  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
OUT = os.path.join(BASE, 'data')
os.makedirs(OUT, exist_ok=True)

ZL = os.path.join(DATA, 'ZL3b-n.txt')
IT = os.path.join(DATA, 'IT2a-n.txt')


def index_lines(lines):
    idx, dups = {}, 0
    for ln in lines:
        k = (ln['page'], ln['line'])
        if k in idx:
            dups += 1
            continue
        idx[k] = ln
    return idx, dups


def line_tokens(ln):
    toks = tokenize_events(ln['body'])
    kept, dropped = [], {'alt': 0, 'unc': 0, 'unknown': 0,
                         'uncertain-space': 0, 'gap': 0}
    for t in toks:
        if t['text'] and all(c.isalpha() and c.islower() for c in t['text']):
            kept.append({'text': t['text'], 'events': list(t['events'])})
        else:
            for e in t['events']:
                dropped[e] += 1
    return kept, dropped


def page_events(kept, dropped):
    ev = dict(dropped)
    for t in kept:
        for e in t['events']:
            ev[e] = ev.get(e, 0) + 1
    return ev


def main():
    zl_meta, zl_lines = parse_lines(ZL)
    it_meta, it_lines = parse_lines(IT)
    zi, zdup = index_lines(zl_lines)
    ii, idup = index_lines(it_lines)
    keys = sorted(set(zi) & set(ii))

    stats = {'aligned': 0, 'identical': 0, 'different': 0, 'gap': 0}
    events = {'ZL': {'alt': 0, 'unc': 0, 'unknown': 0,
                     'uncertain-space': 0, 'gap': 0},
              'IT': {'alt': 0, 'unc': 0, 'unknown': 0,
                     'uncertain-space': 0, 'gap': 0}}
    page_rows = {}
    subs = {}
    occ_zl, occ_it = {}, {}
    locus_events = []
    records = []  # every aligned token pair, for H4

    for k in keys:
        a_kept, a_drop = line_tokens(zi[k])
        b_kept, b_drop = line_tokens(ii[k])
        at = [t['text'] for t in a_kept]
        bt = [t['text'] for t in b_kept]
        for side, ev in (('ZL', page_events(a_kept, a_drop)),
                         ('IT', page_events(b_kept, b_drop))):
            for e, n in ev.items():
                events[side][e] += n
        ops = nw_tokens(at, bt)
        page = k[0]
        pr = page_rows.setdefault(page, {'aligned': 0, 'identical': 0,
                                        'different': 0, 'gap': 0, 'events': 0})
        for op, ia, ib in ops:
            if op == 'M':
                stats['aligned'] += 1
                pr['aligned'] += 1
                t1, t2 = at[ia], bt[ib]
                g1, g2 = eva_glyphs(t1), eva_glyphs(t2)
                for g in g1:
                    occ_zl[g] = occ_zl.get(g, 0) + 1
                for g in g2:
                    occ_it[g] = occ_it.get(g, 0) + 1
                amb = bool(a_kept[ia]['events'] or b_kept[ib]['events'])
                nsub = 0
                if t1 == t2:
                    stats['identical'] += 1
                    pr['identical'] += 1
                else:
                    stats['different'] += 1
                    pr['different'] += 1
                    gops = nw_glyphs(g1, g2)
                    for go, x, y in gops:
                        if go == 'M' and x != y:
                            nsub += 1
                            subs[(x, y)] = subs.get((x, y), 0) + 1
                            locus_events.append({
                                'page': page, 'line': k[1], 'tok': ia,
                                'kind': 'sub', 'zl': x, 'it': y,
                                'zl_word': t1, 'it_word': t2})
                        elif go == 'D':
                            locus_events.append({
                                'page': page, 'line': k[1], 'tok': ia,
                                'kind': 'del', 'zl': x, 'it': None,
                                'zl_word': t1, 'it_word': t2})
                        elif go == 'I':
                            locus_events.append({
                                'page': page, 'line': k[1], 'tok': ia,
                                'kind': 'ins', 'zl': None, 'it': y,
                                'zl_word': t1, 'it_word': t2})
                records.append({'page': page, 'line': k[1], 'tok': ia,
                                'g1': g1, 'g2': g2,
                                'different': t1 != t2, 'amb': amb,
                                'nsub': nsub})
            else:
                stats['gap'] += 1
                pr['gap'] += 1
        pr['events'] += sum(page_events(a_kept, a_drop).values()) + \
            sum(page_events(b_kept, b_drop).values())

    # ---------- H1 ----------
    involved = {}
    for (g1, g2), n in subs.items():
        involved[g1] = involved.get(g1, 0) + n
        involved[g2] = involved.get(g2, 0) + n
    total_events = sum(subs.values())
    ev_list = []
    for (g1, g2), n in subs.items():
        ev_list.extend([(g1, g2)] * n)
    order = sorted(involved, key=lambda g: (-involved[g], g))
    chosen, h1_k = [], None
    for g in order:
        chosen.append(g)
        covered = sum(1 for (x, y) in ev_list if x in chosen or y in chosen)
        if total_events and covered / total_events >= 0.8:
            h1_k = len(chosen)
            break
    h1 = {'min_glyphs_80pct': h1_k, 'glyph_order': order,
          'involvement': involved, 'total_substitution_events': total_events,
          'supported': bool(h1_k is not None and h1_k <= 10)}

    # ---------- split-half ----------
    pages = sorted(page_rows)
    half = {'odd': set(pages[0::2]), 'even': set(pages[1::2])}

    def half_involvement(pset):
        cnt = {}
        for rec in records:
            if rec['page'] not in pset or rec['nsub'] == 0:
                continue
            for g in rec['g1'] + rec['g2']:
                pass
        for le in locus_events:
            if le['page'] not in pset or le['kind'] != 'sub':
                continue
            cnt[le['zl']] = cnt.get(le['zl'], 0) + 1
            cnt[le['it']] = cnt.get(le['it'], 0) + 1
        return cnt

    c_odd, c_even = half_involvement(half['odd']), half_involvement(half['even'])
    glyphs = sorted(set(c_odd) | set(c_even))
    if len(glyphs) > 2:
        rho, p_rho = spearmanr([c_odd.get(g, 0) for g in glyphs],
                               [c_even.get(g, 0) for g in glyphs])
        rho, p_rho = float(rho), float(p_rho)
    else:
        rho, p_rho = float('nan'), float('nan')
    split = {'spearman_rho': rho, 'p': p_rho, 'n_glyphs': len(glyphs),
             'stable': bool(rho >= 0.5)}

    # ---------- register ----------
    reg = {'A': {'pages': [], 'aligned': 0, 'different': 0},
           'B': {'pages': [], 'aligned': 0, 'different': 0}}
    for p, pr in page_rows.items():
        L = zl_meta.get(p, {}).get('L')
        if L in ('A', 'B') and pr['aligned'] >= 20:
            reg[L]['pages'].append(p)
            reg[L]['aligned'] += pr['aligned']
            reg[L]['different'] += pr['different']
    rateA = reg['A']['different'] / reg['A']['aligned'] if reg['A']['aligned'] else float('nan')
    rateB = reg['B']['different'] / reg['B']['aligned'] if reg['B']['aligned'] else float('nan')
    obs_diff = rateA - rateB
    page_list = reg['A']['pages'] + reg['B']['pages']
    nA = len(reg['A']['pages'])
    al = np.array([page_rows[p]['aligned'] for p in page_list])
    df = np.array([page_rows[p]['different'] for p in page_list])
    rng = np.random.default_rng(0)
    null = np.empty(10000)
    for t in range(10000):
        idx = rng.permutation(len(page_list))
        a, b = idx[:nA], idx[nA:]
        ra = df[a].sum() / al[a].sum() if al[a].sum() else 0
        rb = df[b].sum() / al[b].sum() if al[b].sum() else 0
        null[t] = ra - rb
    p_perm = float((np.abs(null) >= abs(obs_diff)).mean())
    register = {'rate_A': rateA, 'rate_B': rateB, 'diff': obs_diff,
                'p_perm': p_perm, 'pages_A': len(reg['A']['pages']),
                'pages_B': len(reg['B']['pages']),
                'tokens_A': int(reg['A']['aligned']),
                'tokens_B': int(reg['B']['aligned']),
                'supported': bool(p_perm <= 0.01 and abs(obs_diff) >= 0.02)}

    # ---------- H4 ----------
    def h4(train_pages, test_pages):
        occ, inv = {}, {}
        for rec in records:
            if rec['page'] not in train_pages:
                continue
            for g in rec['g1'] + rec['g2']:
                occ[g] = occ.get(g, 0) + 1
            if rec['nsub']:
                for g in set(rec['g1'] + rec['g2']):
                    inv[g] = inv.get(g, 0) + 1
        rate = {g: inv.get(g, 0) / occ[g] for g in occ}
        cand = [r for r in records
                if r['page'] in test_pages and (r['different'] or r['amb'])]
        for r in cand:
            r['risk'] = sum(rate.get(g, 0) for g in r['g1'] + r['g2'])
        cand.sort(key=lambda r: (-r['risk'], r['page'], r['line'], r['tok']))
        total = sum(r['nsub'] for r in cand)
        cov, k = 0, None
        for i, r in enumerate(cand):
            cov += r['nsub']
            if total and cov / total >= 0.95:
                k = i + 1
                break
        return {'n_candidates': len(cand), 'n_prefix_95': k,
                'ratio': (k / len(cand)) if k else None,
                'events': total}

    h4a = h4(half['odd'], half['even'])
    h4b = h4(half['even'], half['odd'])
    h4 = {'swap_odd_train': h4a, 'swap_even_train': h4b,
          'supported': bool(h4a['ratio'] is not None and h4b['ratio'] is not None
                            and h4a['ratio'] <= 0.5 and h4b['ratio'] <= 0.5)}

    # ---------- positive injection control ----------
    random.seed(0)
    eligible = [(i, r) for i, r in enumerate(records)
                if not r['different'] and len(r['g1']) >= 3]
    picks = random.sample(eligible, min(200, len(eligible)))
    top_glyphs = [g for g, _ in sorted(occ_zl.items(), key=lambda x: -x[1])[:10]]
    recovered = 0
    for _, r in picks:
        g = list(r['g1'])
        pos = random.randrange(len(g))
        repl = random.choice([x for x in top_glyphs if x != g[pos]])
        g2 = g[:]
        g2[pos] = repl
        ops = nw_glyphs(g2, r['g2'])
        # the injected locus is recovered if the aligned pair is unequal
        if ops and any(o[0] == 'M' and o[1] != o[2] for o in ops):
            recovered += 1
    injection = {'tested': len(picks), 'recovered': recovered,
                 'rate': recovered / len(picks) if picks else None,
                 'valid': bool(picks and recovered / len(picks) >= 0.9)}

    n_cand = sum(1 for r in records if r['different'] or r['amb'])
    candidates = {'aligned_tokens': len(records),
                  'different': sum(1 for r in records if r['different']),
                  'amb_identical': sum(1 for r in records
                                       if r['amb'] and not r['different']),
                  'candidates': n_cand,
                  'candidate_share': n_cand / len(records) if records else None}
    per_page = {}
    for r in records:
        if r['different'] or r['amb']:
            per_page[r['page']] = per_page.get(r['page'], 0) + 1
    candidates['top_pages'] = sorted(per_page.items(), key=lambda x: -x[1])[:15]
    out = {'candidates': candidates, 'zl_it': {
        'lines_matched': len(keys), 'lines_zl': len(zl_lines),
        'lines_it': len(it_lines), 'dup_keys_zl': zdup, 'dup_keys_it': idup,
        'tokens': stats,
        'agreement_rate': stats['identical'] / stats['aligned'] if stats['aligned'] else None},
        'events': events,
        'H1': h1, 'split_half': split, 'H2_register': register, 'H4': h4,
        'injection': injection,
        'n_substitution_events': total_events,
        'top_glyph_involvement': sorted(involved.items(), key=lambda x: -x[1])[:15]}
    with open(os.path.join(OUT, 'loci_summary.json'), 'w') as f:
        json.dump(out, f, indent=2)
    with open(os.path.join(OUT, 'substitutions.csv'), 'w') as f:
        f.write('zl_glyph,it_glyph,count\n')
        for (g1, g2), n in sorted(subs.items(), key=lambda x: (-x[1], x[0])):
            f.write(f'{g1},{g2},{n}\n')
    with open(os.path.join(OUT, 'locus_events.jsonl'), 'w') as f:
        for le in locus_events:
            f.write(json.dumps(le) + '\n')
    for name, obj in (('split_half', split), ('register', register),
                      ('h4_ranking', h4), ('injection', injection)):
        with open(os.path.join(OUT, name + '.json'), 'w') as f:
            json.dump(obj, f, indent=2)
    print(json.dumps(out['zl_it'], indent=2))
    print('events', events)
    print('H1', h1['min_glyphs_80pct'], 'supported', h1['supported'])
    print('split', split)
    print('register', register)
    print('H4', h4)
    print('injection', injection)


if __name__ == '__main__':
    main()
