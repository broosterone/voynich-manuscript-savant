"""Q31 exploration: the sixteen-form rectangle in IT and ZL."""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse_file

DATA = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
PAT = re.compile(r'(o|qo)(k|t)(ee?)(d?y)')
CLEAN = re.compile(r'^[a-z]+$')

def is_prose(meta):
    return len(meta) >= 2 and meta[0] in '@+*=~&' and meta[1] == 'P'

def load(fn):
    parsed = parse_file(str(DATA / fn), 'X')
    rows = []
    for page in parsed['page_order']:
        hdr = parsed['pages'][page]['header']
        lang = hdr.get('L', '?'); hand = hdr.get('H', '?'); quire = hdr.get('Q', '?'); b = hdr.get('B', '?')
        for ln in sorted(parsed['pages'][page]['lines']):
            rec = parsed['pages'][page]['lines'][ln]
            if not is_prose(rec['meta']):
                continue
            for j, (tok, fl) in enumerate(zip(rec['tokens'], rec['flags']), 1):
                if fl or not CLEAN.match(tok):
                    continue
                m = PAT.fullmatch(tok)
                if m:
                    rows.append(dict(page=page, line=ln, field=j, nf=len(rec['tokens']), word=tok,
                                     lang=lang, hand=hand, sheet=quire+b, start=m.group(1),
                                     tall=m.group(2), mid=m.group(3), end=m.group(4)))
    return rows

for fn in ['IT2a-n.txt', 'ZL3b-n.txt']:
    rows = load(fn)
    print(fn, 'targets:', len(rows))
    print('  by word:', Counter(r['word'] for r in rows).most_common())
    print('  by hand:', Counter(r['hand'] for r in rows))
    print('  by lang:', Counter(r['lang'] for r in rows))
    print('  by start+tall:', Counter((r['start'], r['tall']) for r in rows))
    print('  pages:', len({r['page'] for r in rows}))
