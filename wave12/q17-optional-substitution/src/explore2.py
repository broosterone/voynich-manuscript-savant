import sys, collections, statistics
sys.path.insert(0, 'src')
from ivtff import parse_file
DATA = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
for name, path in [('ZL', f'{DATA}/ZL3b-n.txt'), ('IT', f'{DATA}/IT2a-n.txt')]:
    doc = parse_file(path, name)
    rows = []
    for page in doc['page_order']:
        for ln in sorted(doc['pages'][page]['lines']):
            r = doc['pages'][page]['lines'][ln]
            rows.append((page, ln, r['meta'], r['raw'], r['tokens']))
    print('==', name)
    metas = collections.Counter(m.split(',')[0][:2] for _,_,m,_,_ in rows)
    print('meta prefixes:', dict(metas))
    interior = [i for i,(page,ln,m,raw,t) in enumerate(rows) if '<%>' in raw and i>0 and rows[i-1][0]==page]
    print('interior p-starts:', len(interior))
    prevmeta = collections.Counter(rows[i-1][2].split(',')[0][:2] for i in interior)
    print('prev line meta prefix:', dict(prevmeta))
    startmeta = collections.Counter(rows[i][2].split(',')[0][:2] for i in interior)
    print('start line meta prefix:', dict(startmeta))
    # non-P previous lines?
    nonP = [i for i in interior if not rows[i-1][2].startswith(tuple('@+*=')) or 'P' not in rows[i-1][2].split(',')[0]]
    print('prev non-P lines:', len(nonP), [rows[i-1][2] for i in nonP[:8]])
    # page sizes
    pages = collections.Counter(page for page,_,_,_,_ in rows)
    print('pages:', len(pages), 'lines/page median', statistics.median(pages.values()))
