"""Q60 main tests: D1 (pairwise similarity) and D2 (held-out kind prediction), pre-registered."""
import csv
import json

from q60lib import (B_MAIN, CONTRASTS, SEED, d1_pages, d1_prepare, d1_stat, d2_test,
                    jaccard_sets, load_occurrences, mixed_pages, prefix_sim)

ROOT = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave21/q60'
INPUT = ROOT + '/data/input_label_occurrences.csv'
DROP = {'f49v', 'f57v', 'f66r', 'f69r'}


def filt(occ, multi_char=False, no_q=False, drop_pages=()):
    out = []
    for o in occ:
        if multi_char and len(o['token']) < 2:
            continue
        if no_q and '?' in o['token']:
            continue
        if o['page'] in drop_pages:
            continue
        out.append(o)
    return out


def main():
    rows = []
    for tr in ['ZL', 'IT']:
        occ = load_occurrences(INPUT, tr)
        mix = mixed_pages(occ)
        # ---- D1
        variants = [
            ('primary', dict(), None),
            ('S1_multi_char', dict(multi_char=True), None),
            ('S2_no_q', dict(no_q=True), None),
            ('S3_no_diagram_pages', dict(drop_pages=DROP), None),
            ('S4_prefix_sim', dict(), prefix_sim),
            ('S6_length_matched', dict(), None),
        ]
        for name, kw, sim in variants:
            o = filt(occ, **kw)
            m = mixed_pages(o)
            for ka, kb in CONTRASTS:
                pages = d1_pages(m, ka, kb)
                if len(pages) < 2:
                    rows.append(dict(transcription=tr, design='D1', contrast=ka + '_' + kb,
                                     variant=name, stat='nan', p='nan', note='too few pages'))
                    continue
                prep = d1_prepare(o, pages, ka, kb, sim=sim or jaccard_sets)
                use_lm = name == 'S6_length_matched'
                res = d1_stat(prep, B=B_MAIN, seed=SEED, length_matched=use_lm)
                rows.append(dict(transcription=tr, design='D1', contrast=ka + '_' + kb,
                                 variant=name, stat=res['delta_obs'], null_mean=res['null_mean'],
                                 q025=res['null_q'][0], q975=res['null_q'][1],
                                 p=res['p_greater'], B=res['B'], n_pages=res['n_pages'],
                                 n_units=res['n_same_pairs'] + res['n_diff_pairs']))
                print(tr, 'D1', ka, kb, name, 'delta=%.4f p=%.4f' % (res['delta_obs'], res['p_greater']), flush=True)
        # ---- D2
        variants2 = [
            ('primary', dict(), dict()),
            ('S1_multi_char', dict(multi_char=True), dict()),
            ('S2_no_q', dict(no_q=True), dict()),
            ('S3_no_diagram_pages', dict(drop_pages=DROP), dict()),
            ('S5_unigram', dict(), dict(order=1)),
            ('S7_all_pages', dict(), dict(use_all_pages=True)),
        ]
        for name, kw, kw2 in variants2:
            o = filt(occ, **kw)
            m = mixed_pages(o)
            pages = sorted(m)
            res = d2_test(o, pages, B=B_MAIN, seed=SEED, **kw2)
            rows.append(dict(transcription=tr, design='D2', contrast='all_kinds',
                             variant=name, stat=res['T_obs'], null_mean=res['null_mean'],
                             q025=res['null_q'][0], q975=res['null_q'][1],
                             p=res['p_less'], B=res['B'], n_pages=res['n_pages'],
                             n_units=res['n_tokens']))
            print(tr, 'D2', name, 'T=%.4f p=%.4f' % (res['T_obs'], res['p_less']), flush=True)
    keys = ['transcription', 'design', 'contrast', 'variant', 'stat', 'null_mean',
            'q025', 'q975', 'p', 'B', 'n_pages', 'n_units', 'note']
    with open(ROOT + '/data/test_results.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    with open(ROOT + '/data/test_results.json', 'w') as f:
        json.dump(rows, f, indent=1)
    print('done', len(rows))


if __name__ == '__main__':
    main()
