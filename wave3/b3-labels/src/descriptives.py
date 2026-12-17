#!/usr/bin/env python3
"""Descriptive statistics for the B3 label catalogue (no hypothesis test)."""

import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivtff import parse_ivtff, label_loci, describe  # noqa: E402
from shuffle_test import load_pages  # noqa: E402

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FILES = [('ZL', os.path.join(SHARED, 'ZL3b-n.txt')),
         ('IT', os.path.join(SHARED, 'IT2a-n.txt'))]
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')

out = {}
token_sets = {}
for tag, path in FILES:
    pages = load_pages(path)
    by_sec = collections.defaultdict(lambda: {'pages': set(), 'loci': 0, 'tokens': 0,
                                              'types': set()})
    for page, sec, toks in pages:
        if not toks:
            continue
        d = by_sec[sec]
        d['pages'].add(page)
        d['tokens'] += len(toks)
        d['types'].update(toks)
    # loci per section from parse
    meta = {m['page']: m for m in describe(parse_ivtff(path))}
    loci = list(label_loci(parse_ivtff(path)))
    for loc in loci:
        by_sec[meta[loc['page']]['section_range']]['loci'] += 1
    all_toks = [t for p, s, ts in pages for t in ts]
    token_sets[tag] = set(all_toks)
    within = 0
    for p, s, ts in pages:
        c = collections.Counter(ts)
        within += sum(v - 1 for v in c.values() if v > 1)
    total = collections.Counter(all_toks)
    extras = sum(v - 1 for v in total.values())
    out[tag] = {
        'by_section': {k: {'pages_with_labels': len(v['pages']),
                           'label_loci': v['loci'],
                           'tokens': v['tokens'],
                           'unique_types': len(v['types'])}
                       for k, v in by_sec.items()},
        'duplicate_occurrences_total': extras,
        'duplicate_occurrences_within_page': within,
        'duplicate_occurrences_across_pages': extras - within,
        'types_total': len(total),
        'types_singletons_total': sum(1 for v in total.values() if v == 1),
        'token_length_hist': dict(collections.Counter(len(t) for t in all_toks)),
    }

out['overlap_ZL_IT'] = {
    'tokens_union': len(token_sets['ZL'] | token_sets['IT']),
    'tokens_intersection': len(token_sets['ZL'] & token_sets['IT']),
    'jaccard': round(len(token_sets['ZL'] & token_sets['IT']) /
                     len(token_sets['ZL'] | token_sets['IT']), 4),
    'only_ZL': len(token_sets['ZL'] - token_sets['IT']),
    'only_IT': len(token_sets['IT'] - token_sets['ZL']),
}

with open(os.path.join(DATA, 'descriptives.json'), 'w') as fh:
    json.dump(out, fh, indent=2)
    fh.write('\n')
print(json.dumps(out, indent=2))
