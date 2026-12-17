"""Exploration: paragraph starts, previous-line lengths, gallows counts (ZL/IT)."""
import sys, json, statistics
sys.path.insert(0, 'src')
from ivtff import parse_file

DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'

def lines_of(path, name):
    doc = parse_file(path, name)
    out = []
    for page in doc['page_order']:
        rec = doc['pages'][page]
        for ln in sorted(rec['lines']):
            r = rec['lines'][ln]
            toks = r['tokens']
            nchar = sum(len(t) for t in toks)
            out.append(dict(page=page, ln=ln, raw=r['raw'], tokens=toks, nchar=nchar))
    return out

for name, path in [('ZL', f'{DATA}/ZL3b-n.txt'), ('IT', f'{DATA}/IT2a-n.txt')]:
    L = lines_of(path, name)
    pstart = [x for x in L if '<%>' in x['raw']]
    interior = [i for i,x in enumerate(L) if '<%>' in x['raw'] and i>0 and L[i-1]['page']==x['page']]
    print(name, 'lines', len(L), 'paragraph starts', len(pstart), 'interior', len(interior))
    # gallows counts at paragraph starts
    import collections
    cnt = collections.Counter()
    for i in interior:
        for t in L[i]['tokens']:
            for c in t:
                if c in 'ktpf': cnt[c]+=1
    print('  gallows at interior p-starts:', dict(cnt))
    # previous line length distribution
    prev = [L[i-1]['nchar'] for i in interior]
    med = statistics.median(prev)
    print('  prev line chars: median', med, 'min', min(prev), 'max', max(prev), 'n', len(prev))
    # page median line lengths
    pages = collections.defaultdict(list)
    for x in L: pages[x['page']].append(x['nchar'])
    pm = {p: statistics.median(v) for p,v in pages.items()}
    s = [pm[L[i]['page']] - L[i-1]['nchar'] for i in interior]
    print('  s = page_median - prev_len: median', statistics.median(s), 'q10/q90', sorted(s)[len(s)//10], sorted(s)[9*len(s)//10])
