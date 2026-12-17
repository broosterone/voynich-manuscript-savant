#!/usr/bin/env python3
"""Build the B3 label catalogue (labels.csv, label_loci.csv, ...).

Reads the read-only ZL and IT IVTFF transcriptions and writes all
outputs into ../data relative to this script.
"""

import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivtff import parse_ivtff, label_loci, describe  # noqa: E402

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FILES = [
    ('ZL', os.path.join(SHARED, 'ZL3b-n.txt')),
    ('IT', os.path.join(SHARED, 'IT2a-n.txt')),
]
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')


def collect(tag, path):
    pages = parse_ivtff(path)
    meta = {m['page']: m for m in describe(pages)}
    loci = list(label_loci(pages))
    rows = []
    for loc in loci:
        info = meta[loc['page']]
        for tok in loc['tokens']:
            rows.append({
                'transcription': tag,
                'label': tok,
                'page': loc['page'],
                'section': info['section_range'],
                'count': 1,
            })
    # aggregate to label,page,section,count
    agg = collections.Counter()
    for r in rows:
        agg[(r['label'], r['page'], r['section'])] += 1
    label_rows = [
        {'label': k[0], 'page': k[1], 'section': k[2], 'count': v,
         'transcription': tag}
        for k, v in agg.items()
    ]
    label_rows.sort(key=lambda r: (r['section'], r['page'], r['label']))
    loci_rows = []
    for loc in loci:
        info = meta[loc['page']]
        loci_rows.append({
            'transcription': tag,
            'page': loc['page'],
            'locus': loc['num'],
            'prefix': loc['prefix'],
            'qualifier': loc['qual'],
            'section': info['section_range'],
            'raw': loc['raw'],
            'cleaned': loc['text'],
            'tokens': ' '.join(loc['tokens']),
        })
    return pages, meta, label_rows, loci_rows


def main():
    os.makedirs(DATA, exist_ok=True)
    all_labels, all_loci = [], []
    summary = {}
    page_meta = None
    for tag, path in FILES:
        pages, meta, labels, loci = collect(tag, path)
        all_labels.extend(labels)
        all_loci.extend(loci)
        if page_meta is None:
            page_meta = meta
        toks = [t for loc in loci for t in loc['tokens'].split(' ') if t]
        summary[tag] = {
            'pages_total': len(pages),
            'pages_with_labels': len({r['page'] for r in labels}),
            'label_loci': len(loci),
            'tokens': len(toks),
            'unique_token_types': len(set(toks)),
            'single_char_tokens': sum(1 for t in toks if len(t) == 1),
            'tokens_with_question_mark': sum(1 for t in toks if '?' in t),
            'multiword_loci': sum(1 for r in loci if ' ' in r['tokens']),
            'empty_cleaned_loci': sum(1 for r in loci if not r['tokens']),
            'loci_by_section': dict(collections.Counter(r['section'] for r in loci)),
            'tokens_by_section': dict(collections.Counter(
                r['section'] for r in loci for _ in r['tokens'].split())),
        }

    with open(os.path.join(DATA, 'labels.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['label', 'page', 'section', 'count',
                                          'transcription'])
        w.writeheader()
        w.writerows(all_labels)

    with open(os.path.join(DATA, 'label_loci.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['transcription', 'page', 'locus',
                                          'prefix', 'qualifier', 'section',
                                          'raw', 'cleaned', 'tokens'])
        w.writeheader()
        w.writerows(all_loci)

    with open(os.path.join(DATA, 'section_pages.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['page', 'folio', 'section_range',
                                          'section_comment', 'comments'])
        w.writeheader()
        for m in page_meta.values():
            w.writerow(m)

    with open(os.path.join(DATA, 'summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)
        fh.write('\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
