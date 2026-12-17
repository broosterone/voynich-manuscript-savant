#!/usr/bin/env python3
"""Template segmentation of ZL words: onset class + stem + suffix class."""
from __future__ import annotations
import re, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ivtff

SHARED = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
P_META = re.compile(r'^[@+=&*]P')
MULTI = ('cth','ckh','cph','cfh','ch','sh')
SUFFIXES = ('edy','dy','aiin','ey','ol','ar','al','or','in')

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
            if not P_META.match(entry['meta']): continue
            toks = [t for t in (eva_token(x) for x in entry['tokens']) if t]
            if toks: lines.append(toks)
    return lines

def split_glyphs(word):
    out, i = [], 0
    while i < len(word):
        for m in MULTI:
            if word.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(word[i]); i += 1
    return out

def onset_of(word):
    if word.startswith('qo'): return 'qo'
    for m in ('cth','ckh','cph','cfh','ch','sh'):
        if word.startswith(m): return m
    return word[0]

def suffix_of(word):
    for s in SUFFIXES:
        if word.endswith(s) and len(word) > len(s):
            return s
    return word[-1]

lines = load_ivtff(SHARED / 'ZL3b-n.txt')
toks = [w for ln in lines for w in ln]
onc, sfc, stemc = Counter(), Counter(), Counter()
tpl = Counter()
recon = 0
for w in toks:
    o = onset_of(w); s = suffix_of(w)
    stem = w[len(o):len(w)-len(s)] if len(w) > len(o)+len(s) else ''
    if len(w) >= len(o)+len(s) and w.startswith(o) and w.endswith(s): recon += 1
    onc[o]+=1; sfc[s]+=1; stemc[stem]+=1; tpl[(o,s)]+=1
print('tokens', len(toks), 'reconstructed', recon, f'({recon/len(toks):.3f})')
print('onsets', len(onc), onc.most_common(20))
print('suffixes', len(sfc), sfc.most_common(20))
print('stems', len(stemc), 'top', stemc.most_common(15))
print('templates', len(tpl), tpl.most_common(20))
print('empty stem share', stemc['']/len(toks))
# type economy under independent-slot product (expected distinct)
print('max types if free product', len(onc)*len(sfc)*len(stemc))
