import re, collections
path='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
words=[]
for ln in open(path, encoding='utf-8'):
    if not re.match(r'<f[^.]+\.\d+,', ln): continue
    body=ln.split('>',1)[1] if '>' in ln else ''
    body=re.sub(r'<[^>]*>','',body)
    body=re.sub(r'\{[^}]*\}','',body)
    body=re.sub(r'\[[^\]]*\]','',body)
    body=body.replace(',','.')
    for w in re.split(r'[.\s]+', body):
        if w: words.append(w)
text=''.join(words)
c=collections.Counter(text)
print('chars', c.most_common(20))
def bg(a,b): return sum(text[i:i+2]==a+b for i in range(len(text)-1))
for pair in ['te','ke','et','ek','ta','ka','to','ko','ee']:
    print('bigram',pair,bg(*pair))
# next char after f / p / te / ke / t / k
def nextdist(prefix, n=1):
    cnt=collections.Counter()
    L=len(prefix)
    for i in range(len(text)-L):
        if text[i:i+L]==prefix:
            j=i+L+n-1
            if j<len(text): cnt[text[j]]+=1
    return cnt
for g in ['f','p','t','k','te','ke']:
    d=nextdist(g)
    tot=sum(d.values())
    print('after',repr(g),'n=',tot,'top:',[(ch,round(v/tot,3)) for ch,v in d.most_common(8)])
# occurrences with >=2 following chars within word
def tailcounts(glyph):
    n2=n3=0; tot=0
    for w in words:
        idx=0
        while True:
            i=w.find(glyph, idx)
            if i<0: break
            tot+=1
            if len(w)-i-1>=2: n2+=1
            if len(w)-i-1>=3: n3+=1
            idx=i+1
    return tot,n2,n3
for g in 'fp':
    print('glyph',g,'total,>=2 after,>=3 after:',tailcounts(g))
