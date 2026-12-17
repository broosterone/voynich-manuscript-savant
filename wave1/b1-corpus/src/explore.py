import re, collections, sys
BASE='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/'
def locus_lines(fn):
    out=[]
    for ln in open(BASE+fn, encoding='utf-8'):
        ln=ln.rstrip('\n')
        m=re.match(r'^<([^>]+)>\s*(.*)$', ln)
        if m and not m.group(1).startswith('!'):
            out.append((m.group(1), m.group(2)))
    return out
for fn in ['ZL3b-n.txt','IT2a-n.txt','GC2a-n.txt']:
    L=locus_lines(fn)
    # strip inline codes for char inventory
    chars=collections.Counter()
    for loc,txt in L:
        t=re.sub(r'<[^>]*>','',txt)
        for ch in t: chars[ch]+=1
    print(fn, 'locus lines:', len(L))
    print(' chars:', ''.join(sorted(chars)))
    print(' code usage:', collections.Counter(re.findall(r'<[^>]*>', ' '.join(t for _,t in L))).most_common(12))
