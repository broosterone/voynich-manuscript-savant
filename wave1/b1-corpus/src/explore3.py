import re, collections
BASE='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/'
LOC=re.compile(r'^<([^>]+)>\s*(.*)$')
def loci(fn):
    out=[]
    for ln in open(BASE+fn, encoding='utf-8'):
        ln=ln.rstrip('\n')
        m=LOC.match(ln)
        if not m: continue
        loc=m.group(1)
        if loc.startswith('!'): continue
        out.append((loc, m.group(2)))
    return out
def pagemap(fn):
    pm=collections.defaultdict(dict)
    for loc,txt in loci(fn):
        if '.' in loc:
            p,n=loc.split(',')[0].split('.',1)
            pm[p][int(n)]=txt
    return pm
Z=pagemap('ZL3b-n.txt'); I=pagemap('IT2a-n.txt'); G=pagemap('GC2a-n.txt')
print('ZL pages', len(Z), 'IT pages', len(I), 'GC pages', len(G))
print('ZL-only pages:', sorted(set(Z)-set(I)))
print('IT-only pages:', sorted(set(I)-set(Z)))
print('GC-only vs IT:', sorted(set(G)-set(I)))
print('IT-only vs GC:', sorted(set(I)-set(G)))
print()
print('pages with differing line sets (ZL vs IT):')
cnt=0
for p in sorted(set(Z)&set(I)):
    lz=set(Z[p]); li=set(I[p])
    if lz!=li:
        cnt+=1
        if cnt<=40: print(' ', p, 'ZL', len(lz), 'IT', len(li), 'ZL-only', sorted(lz-li)[:8], 'IT-only', sorted(li-lz)[:8])
print(' total pages with differing line sets:', cnt, 'of', len(set(Z)&set(I)))
print()
# line counts total
print('total numbered loci: ZL', sum(len(v) for v in Z.values()), 'IT', sum(len(v) for v in I.values()), 'GC', sum(len(v) for v in G.values()))
# empty text lines
for name,pm in [('ZL',Z),('IT',I)]:
    e=[(p,n) for p,d in pm.items() for n,t in d.items() if not t.strip()]
    print(name, 'empty numbered loci:', len(e), e[:10])
