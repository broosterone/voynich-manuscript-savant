import json, csv, re
ROOT='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16'
SHARED='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'
D=ROOT+'/wave14/q48/data/codex/manuscrit'
recs=json.load(open(D+'/all_star_labels.json'))['records']

def lines(path):
    return open(path, encoding='utf-8', errors='replace').read().splitlines()

ZL=lines(SHARED+'/ZL3b-n.txt'); IT=lines(SHARED+'/IT2a-n.txt')
# index records per source/locus
from collections import defaultdict
rec=defaultdict(dict)
for x in recs:
    rec[x['source']][x['locus']]=x
ok=bad=0
badlist=[]
for src,L in [('ZL',ZL),('IT',IT)]:
    for loc,x in rec[src].items():
        ln=x['source_line']
        got=L[ln-1]
        m=re.search(r'\.(\S+)\s*$', got)
        # extract group after last dot-locus marker
        m2=re.match(r'<[^>]*>\s*(.*)$', got)
        rawfield=(m2.group(1) if m2 else got).strip()
        if rawfield==x['raw']:
            ok+=1
        else:
            bad+=1; badlist.append((src,loc,ln,x['raw'],rawfield))
print('checked',ok+bad,'match',ok,'mismatch',bad)
for b in badlist[:10]: print(b)
# how many loci per source
print('records per source', {s:len(rec[s]) for s in rec})
