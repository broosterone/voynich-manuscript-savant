"""Build the B4 label-register occurrence table from the IVTFF files.

Reads (read-only) the shared transcriptions, parses all L loci with the
extended prefix set, assigns section (folio range, primary), register
and mode, checks the strict b3 subset, and writes data/ tables.

Run: python3 src/build_registers.py
"""

import csv
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from ivtff_ext import parse_ivtff, section_by_range, section_from_comment, mode_of

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'data')

FILES = {'ZL': os.path.join(DATA, 'ZL3b-n.txt'),
         'IT': os.path.join(DATA, 'IT2a-n.txt')}

STRICT_PREFIXES = {'@', '+', '*', '='}

# Primary named registers: register name from (section, qualifier).
def named_register(section, qual):
    if section == 'astronomical':
        return 'star' if qual == 's' else 'astro-other'
    if section == 'balneological':
        return 'baigneuse' if qual == 'n' else 'baln-other'
    if section == 'herbal':
        return 'herbal'
    if section == 'pharmaceutical':
        return 'pharma'
    return 'text' if section == 'text' else 'other'


PRIMARY = {'star', 'baigneuse', 'herbal', 'pharma'}


def build():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    summary = {}
    for tr, path in FILES.items():
        pages = parse_ivtff(path)
        page_meta = {p['page']: p for p in pages}
        n_loci = 0
        n_tokens = 0
        strict_loci = 0
        strict_tokens = 0
        for p in pages:
            sec_range = section_by_range(p['page'])
            sec_comment = section_from_comment(p['comments']) or 'unmapped'
            for loc in p['loci']:
                if loc['type'] != 'L':
                    continue
                n_loci += 1
                n_tokens += len(loc['tokens'])
                if loc['prefix'] in STRICT_PREFIXES:
                    strict_loci += 1
                    strict_tokens += len(loc['tokens'])
                reg = named_register(sec_range, loc['qual'])
                mode = mode_of(loc['prefix'])
                for tok in loc['tokens']:
                    rows.append({
                        'transcription': tr,
                        'page': p['page'],
                        'locus': loc['num'],
                        'prefix': loc['prefix'],
                        'qual': loc['qual'],
                        'section_range': sec_range,
                        'section_comment': sec_comment,
                        'register': reg,
                        'mode': mode,
                        'token': tok,
                    })
        summary[tr] = {
            'pages': len(pages),
            'label_loci_all': n_loci,
            'label_tokens_all': n_tokens,
            'label_loci_strict_b3': strict_loci,
            'label_tokens_strict_b3': strict_tokens,
        }
    with open(os.path.join(OUT, 'label_occurrences.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, 'parse_summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)
    return rows, summary


def compositions(rows):
    """Composition tables: section x prefix x qual, register x mode, pages."""
    tables = {}
    for tr in ['ZL', 'IT']:
        sub = [r for r in rows if r['transcription'] == tr]
        comp = defaultdict(Counter)
        for r in sub:
            comp['section_prefix_qual'][(r['section_range'], r['prefix'], r['qual'])] += 1
            comp['register_mode'][(r['register'], r['mode'])] += 1
        tables[tr] = {k: {' | '.join(map(str, key)): v for key, v in c.items()}
                      for k, c in comp.items()}
    with open(os.path.join(OUT, 'composition.json'), 'w') as fh:
        json.dump(tables, fh, indent=2)


if __name__ == '__main__':
    rows, summary = build()
    compositions(rows)
    print(json.dumps(summary, indent=2))
    print('occurrences:', len(rows))
