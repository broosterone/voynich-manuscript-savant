import sys, collections, re
sys.path.insert(0, 'src')
import ivtff
SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
for name, fn in [('ZL','ZL3b-n.txt'), ('IT','IT2a-n.txt')]:
    doc = ivtff.parse_file(f'{SHARED}/{fn}', name)
    spans = []
    state = None
    outside = 0
    outside_plines = 0
    examples = []
    for page in doc['page_order']:
        for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
            raw = rec['raw']
            if '<%>' in raw: state = (page, lineno)
            if state is None:
                outside += 1
                if rec['meta'].endswith('P0') or 'P' in rec['meta']: outside_plines += 1
            if '<$>' in raw:
                spans.append((state, (page, lineno)))
                state = None
    # find spans with label lines
    nlab = 0
    for (p0,l0),(p1,l1) in spans:
        labs = []
        for page in [p0]:
            for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
                if l0 <= lineno <= l1 and not (rec['meta'].endswith('P0') or rec['meta'][-2] in 'P' or 'P' in rec['meta'][:2]):
                    labs.append((lineno, rec['meta']))
        if labs and len(examples) < 3: examples.append(((p0,l0,p1,l1), labs))
        if labs: nlab += 1
    print(name, 'spans', len(spans), 'lines outside spans', outside, 'of which P-ish', outside_plines, 'spans with non-P lines', nlab)
    for e in examples: print('  ', e)
