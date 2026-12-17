import csv, time
from collections import Counter, defaultdict

LAB='/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave14/q48/data/codex/manuscrit/labels.csv'
rows=list(csv.DictReader(open(LAB)))
kept=[r for r in rows if r['source']=='both' and r['reason']=='kept' and r['anchor']=='0']
groups=[]
for r in kept:
    groups += r['ZL'].split('.')
order=sorted(set(groups), key=lambda w:(len(w),w))
FIXED=frozenset(['a','t','y','l','o','ch','r','d','p'])
WIDTH=3; CAP=26
solutions=set()

def search(book):
    book=set(book)
    forbids={a[:i] for a in book for i in range(1,len(a))}
    for word in order:
        i=0
        while i<len(word):
            for n in range(1,min(WIDTH,len(word)-i)+1):
                if word[i:i+n] in book:
                    i+=n; break
            else:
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

t0=time.time(); search(FIXED); print('tables',len(solutions),'t',round(time.time()-t0,1))

def parse(word, book):
    out=[]; i=0
    while i<len(word):
        for n in range(1,min(WIDTH,len(word)-i)+1):
            if word[i:i+n] in book:
                out.append(word[i:i+n]); i+=n; break
        else:
            return None
    return tuple(out)

segs=defaultdict(set)
for book in solutions:
    for w in order:
        segs[w].add(parse(w,book))

print('word  nseg  lengths')
for w in order:
    ss=segs[w]
    print(w, len(ss), sorted({len(s) for s in ss}))

I=frozenset('a ch ck cp ct d e f h i k l n o p r s t y'.split())
II=frozenset('a ch ck cp cth d e f h i k l n o p r s t y'.split())
print('I in solutions', I in solutions, 'octhey', parse('octhey',I))
print('II in solutions', II in solutions, 'octhey', parse('octhey',II))
print('octhey segmentations:', sorted(segs['octhey'], key=lambda s:(len(s),s)))
ct=[b for b in solutions if 'ct' in b]; cth=[b for b in solutions if 'cth' in b]
print('tables with ct',len(ct),'with cth',len(cth),'with both',len([b for b in solutions if 'ct' in b and 'cth' in b]))
