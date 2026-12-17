#!/usr/bin/env python3
"""First look at ZL word structure for template design."""
from __future__ import annotations
import re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ivtff

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
P_META = re.compile(r'^[@+=&*]P')

def eva_token(tok):
    tok = tok.replace("'", '')
    return tok if re.fullmatch(r'[a-z]+', tok) else None

def load_ivtff(path):
    parsed = ivtff.parse_file(str(path), path.name)
    lines = []
    for page in parsed['page_order']:
        rec = parsed['pages'][page]
        for lineno in sorted(rec['lines']):
            entry = rec['lines'][lineno]
            if not P_META.match(entry['meta']):
                continue
            toks = [t for t in (eva_token(x) for x in entry['tokens']) if t]
            if toks:
                lines.append(toks)
    return lines

lines = load_ivtff(SHARED / 'ZL3b-n.txt')
toks = [w for ln in lines for w in ln]
c = Counter(toks)
print('lines', len(lines), 'tokens', len(toks), 'types', len(c))
hapax = sum(1 for v in c.values() if v == 1)
print('hapax types', hapax, 'hapax share of types', round(hapax/len(c),3), 'hapax share of tokens', round(hapax/len(toks),3))
print('top 30 words:', c.most_common(30))
print('length dist:', Counter(len(w) for w in toks).most_common())
# glyph frequency (raw chars as proxy)
g = Counter(ch for w in toks for ch in w)
print('char freq:', g.most_common(40))
# word-initial and final chars
ini = Counter(w[0] for w in toks); fin = Counter(w[-1] for w in toks)
print('initial:', ini.most_common(20))
print('final  :', fin.most_common(20))
# initial bigrams
ini2 = Counter(w[:2] for w in toks)
print('initial2:', ini2.most_common(25))
fin2 = Counter(w[-2:] for w in toks)
print('final2:', fin2.most_common(25))
fin3 = Counter(w[-3:] for w in toks)
print('final3:', fin3.most_common(25))
