"""Q65: priority table of letterform confusions and folio -> IIIF service map.

Run: python3 src/run_priority.py
Outputs: data/priority_confusions.csv, data/iiif_services.csv
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
OUT = os.path.join(BASE, 'data')


def main():
    pairs = Counter()
    examples = defaultdict(list)
    for line in open(os.path.join(OUT, 'locus_events.jsonl')):
        e = json.loads(line)
        if e['kind'] != 'sub':
            continue
        key = tuple(sorted((e['zl'], e['it'])))
        pairs[key] += 1
        if len(examples[key]) < 5:
            examples[key].append(f"{e['page']}.{e['line']}.{e['tok']}:"
                                 f"{e['zl_word']}/{e['it_word']}")
    total = sum(pairs.values())
    with open(os.path.join(OUT, 'priority_confusions.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['glyph_1', 'glyph_2', 'count', 'share_of_substitutions',
                    'cumulative_share', 'examples'])
        cum = 0
        for (a, b), n in pairs.most_common():
            cum += n
            w.writerow([a, b, n, round(n / total, 4), round(cum / total, 4),
                        '; '.join(examples[a, b])])
    # IIIF services
    m = json.load(open(os.path.join(DATA_SHARED, 'manifest.json')))
    with open(os.path.join(OUT, 'iiif_services.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['label', 'service_id', 'full_image'])
        for c in m['items']:
            lab = c.get('label', {})
            lab = lab.get('none', [None])[0] if isinstance(lab, dict) else lab
            try:
                body = c['items'][0]['items'][0]['body']
                svc = body.get('service', [{}])[0].get('id')
                img = body.get('id')
                if not svc and img and img.endswith('/full/full/0/default.jpg'):
                    svc = img[:-len('/full/full/0/default.jpg')]
            except Exception:
                svc = img = None
            w.writerow([lab, svc, img])
    print('priority pairs:', len(pairs), 'total subs:', total)
    print('iiif rows:', len(m['items']))


if __name__ == '__main__':
    main()
