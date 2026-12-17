"""Descriptive design inputs: line widths, lengths, token counts. No target statistics."""
import sys, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'

for fn, name in [('ZL3b-n.txt','ZL'), ('IT2a-n.txt','IT')]:
    parsed = parse_file(str(SHARED/fn), name)
    widths, nwords, lens, dirty, endmark = [], [], [], 0, 0
    for page in parsed['page_order']:
        for lineno in sorted(parsed['pages'][page]['lines']):
            rec = parsed['pages'][page]['lines'][lineno]
            if not is_prose(rec['meta']):
                continue
            toks = [t.lower() for t in rec['tokens']]
            if not toks:
                continue
            w = sum(len(t) for t in toks) + (len(toks)-1)
            widths.append(w); nwords.append(len(toks))
            lens.extend(len(t) for t in toks)
            dirty += sum(1 for t in toks if not __import__('re').match(r'^[a-z]{1,20}$', t))
            endmark += ('<$>' in rec['raw'])
    widths.sort(); nwords.sort()
    def q(a,p): return a[int(p*(len(a)-1))]
    print(name, 'lines', len(widths), 'tokens', len(lens), 'dirty', dirty, 'endmarked', endmark)
    print('  width min/med/max', widths[0], q(widths,.5), widths[-1], 'mean %.1f' % statistics.mean(widths))
    print('  words/line min/med/max', nwords[0], q(nwords,.5), nwords[-1], 'mean %.2f' % statistics.mean(nwords))
    print('  word len mean %.2f' % statistics.mean(lens), 'max', max(lens))
