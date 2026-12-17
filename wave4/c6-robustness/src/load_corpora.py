"""Load ZL, IT and GC token lines from the shared IVTFF files (read-only).

Normalisation (documented in REPORT):
- IVTFF 2.0 parsing via ivtff.py (from wave1/b1-corpus).
- ZL/IT tokens lowercased; GC keeps case (v101 case is meaningful: A != a).
- Tokens containing '?', '@NNN' high-ascii refs or leftover markup are dropped
  from the mapped analyses but counted in the inventory.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ivtff import parse_file

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt', 'GC': 'GC2a-n.txt'}

def load(name, lowercase):
    path = os.path.join(SHARED, FILES[name])
    return parse_file(path, name, lowercase=lowercase)

def locus_key(page, lineno):
    return f'{page}.{lineno}'

def flatten(doc):
    """{page: {header, lines}} -> ordered list of locus records."""
    out = []
    for page in doc['page_order']:
        p = doc['pages'][page]
        for lineno in sorted(p['lines']):
            rec = p['lines'][lineno]
            out.append({
                'page': page, 'line': lineno, 'locus': locus_key(page, lineno),
                'meta': rec['meta'], 'tokens': rec['tokens'],
                'flags': rec['flags'],
            })
    return out

def main():
    docs = {'ZL': load('ZL', True), 'IT': load('IT', True), 'GC': load('GC', False)}
    data = {k: flatten(v) for k, v in docs.items()}
    out = os.path.join(os.path.dirname(__file__), '..', 'data', 'lines_all.json')
    with open(out, 'w') as fh:
        json.dump(data, fh)
    for k, recs in data.items():
        ntok = sum(len(r['tokens']) for r in recs)
        print(k, 'lines', len(recs), 'tokens', ntok)
    # locus overlap
    keys = {k: {r['locus'] for r in recs} for k, recs in data.items()}
    print('ZL&IT', len(keys['ZL'] & keys['IT']), 'ZL&GC', len(keys['ZL'] & keys['GC']),
          'IT&GC', len(keys['IT'] & keys['GC']), 'all3', len(keys['ZL'] & keys['IT'] & keys['GC']))

if __name__ == '__main__':
    main()
