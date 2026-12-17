import sys, collections, re
sys.path.insert(0, 'src')
import ivtff
SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'

def trailing_sep(raw):
    # strip comments and end-of-paragraph mark
    t = re.sub(r'<!.*?>', '', raw)
    t = t.replace('<$>', '').replace('<%>', '')
    t = t.rstrip()
    if not t: return 'EMPTY'
    for s in ('<->', '<~>'):
        if t.endswith(s): return s
    return t[-1]

for name, fn in [('ZL','ZL3b-n.txt'), ('IT','IT2a-n.txt')]:
    doc = ivtff.parse_file(f'{SHARED}/{fn}', name)
    pages = doc['page_order']
    print(name, 'pages', len(pages))
    # paragraph spans from marks
    spans = []  # (page_start, line_start, page_end, line_end)
    state = None
    nonP = collections.Counter()
    tail = collections.Counter()
    for page in pages:
        for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
            raw = rec['raw']
            if '<%>' in raw:
                assert state is None, (page, lineno, state)
                state = (page, lineno)
            if '<$>' in raw:
                assert state is not None, (page, lineno)
                spans.append(state + (page, lineno))
                state = None
            tail[trailing_sep(raw)] += 1
            if state is not None and not rec['meta'].startswith(('P', 'p')):
                nonP[rec['meta']] += 1
    print('  spans', len(spans), 'cross-page', sum(1 for s in spans if s[0] != s[2]))
    print('  non-P meta inside spans:', nonP.most_common())
    print('  trailing char counts:', tail.most_common(12))
    # section comments
    sec = collections.Counter()
    cur = None
    for page in pages:
        hdr = doc['pages'][page]['header']
        sec[hdr.get('X', '-')] += 1
    print('  $X values:', sec.most_common())
