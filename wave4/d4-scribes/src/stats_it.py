import sys, collections, statistics
sys.path.insert(0, 'src')
from ivtff import parse, page_tokens
P='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt'
meta, pages = parse(P)
toks = page_tokens(pages, 'P')
lens=[len(v) for v in toks.values()]
print('pages', len(pages), 'with text', sum(1 for x in lens if x), 'total tokens', sum(lens))
print('median', statistics.median(lens), 'max', max(lens))
print('pages >=50', sum(1 for x in lens if x>=50))
sel=[k for k,v in toks.items() if len(v)>=50]
print('L dist >=50', collections.Counter(meta.get(k,{}).get('L') for k in sel))
print('headers with L', collections.Counter(f.get('L') for f in meta.values()))
