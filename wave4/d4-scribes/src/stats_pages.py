import sys, collections
sys.path.insert(0, 'src')
from ivtff import parse, page_tokens
P='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
meta, pages = parse(P)
toks = page_tokens(pages, 'P')
counts = sorted(((len(v), k) for k, v in toks.items()), reverse=True)
print('pages parsed:', len(pages), 'with P text:', sum(1 for v in toks.values() if v))
print('total P tokens:', sum(len(v) for v in toks.values()))
import statistics
lens=[len(v) for v in toks.values()]
print('token count distribution: min', min(lens), 'median', statistics.median(lens), 'max', max(lens))
for th in (20, 30, 40, 50, 60, 80, 100):
    print('pages >=', th, sum(1 for x in lens if x>=th))
print('smallest 20:', counts[-20:])
print('largest 5:', counts[:5])
# L distribution among pages >=50
for th in (50,):
    sel=[k for k,v in toks.items() if len(v)>=th]
    c=collections.Counter(meta.get(k,{}).get('L') for k in sel)
    print('L dist for >=',th, c)
