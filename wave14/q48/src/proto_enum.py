import csv, sys, time

LAB='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave14/q48/data/codex/manuscrit/labels.csv'
rows=list(csv.DictReader(open(LAB)))
kept=[r for r in rows if r['source']=='both' and r['reason']=='kept' and r['anchor']=='0']
groups=[]
for r in kept:
    groups += r['ZL'].split('.')
groups=sorted(set(groups), key=lambda w:(len(w),w))
FIXED=frozenset(['a','t','y','l','o','ch','r','d','p'])
WIDTH=3; CAP=26

solutions=set()
nodes=0
t0=time.time()

def search(book):
    global nodes
    nodes+=1
    if nodes>200000:
        raise RuntimeError('node cap')
    book=set(book)
    forbids={a[:i] for a in book for i in range(1,len(a))}
    for wi,word in enumerate(groups):
        i=0
        while i<len(word):
            for n in range(1,min(WIDTH,len(word)-i)+1):
                if word[i:i+n] in book:
                    i+=n; break
            else:
                # branch on new code starting here
                seen=set()
                for n in range(1,min(WIDTH,len(word)-i)+1):
                    x=word[i:i+n]
                    if x in forbids: continue
                    if any(x.startswith(a) or a.startswith(x) for a in book): continue
                    if len(book)>=CAP: continue
                    if x in seen: continue
                    seen.add(x)
                    search(book|{x})
                return
    solutions.add(frozenset(book))

search(FIXED)
print('solutions',len(solutions),'nodes',nodes,'time',round(time.time()-t0,2))
from collections import Counter
print(Counter(len(s) for s in solutions))
