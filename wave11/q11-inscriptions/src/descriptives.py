"""Descriptive counts used to define nulls (no linkage statistic is computed here)."""
import sys, collections
sys.path.insert(0, 'src')
from parse_ivtff import read_ivtff, page_loci

ZL = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
IT = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'

for name, path in (('ZL', ZL), ('IT', IT)):
    loci = read_ivtff(path)
    print('==', name)
    for page in ('f75v', 'f76r'):
        pl = page_loci(loci, page)
        prose = [w for l in pl if l['klass'].startswith('P') for w in l['words']]
        labels = [w for l in pl if l['klass'].startswith('L') and l['klass'] != 'L0' for w in l['words']]
        signs = [w for l in pl if l['klass'] == 'L0' for w in l['words']]
        print(page, 'loci', len(pl), 'prose words', len(prose), 'label words', len(labels), 'L0 signs', len(signs), signs)
        if page == 'f76r':
            ini = collections.Counter(w[0] for w in prose if w)
            print('  initials:', dict(sorted(ini.items(), key=lambda kv: -kv[1])))
    # pages with @Ln in quire M-ish range (f67-f84)
    lab_pages = collections.Counter()
    for l in loci:
        if l['klass'] == 'Ln':
            lab_pages[l['page']] += 1
    m_pages = {p: c for p, c in lab_pages.items() if p.startswith('f') and 67 <= int(''.join(ch for ch in p.split('v')[0].split('r')[0] if ch.isdigit()) or 0) <= 84}
    print('  Ln pages in f67-f84:', dict(sorted(m_pages.items())))
