import re, collections
path='/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
words=[]
for ln in open(path, encoding='utf-8'):
    m=re.match(r'<f[^.]+\.(\d+),', ln)
    if not m: continue
    body=ln.split('>',1)[1] if '>' in ln else ''
    body=re.sub(r'<[^>]*>','',body)
    body=re.sub(r'\{[^}]*\}','',body)
    body=re.sub(r'\[[^\]]*\]','',body)
    body=body.replace(',','.')
    for w in re.split(r'[.\s]+', body):
        w=w.strip()
        if w: words.append(w)
print('tokens',len(words))
cnt=collections.Counter(''.join(words))
tot=sum(cnt.values())
for ch in 'fptk':
    print(ch, cnt[ch], round(cnt[ch]/tot*100,3),'%')
wf=[w for w in words if 'f' in w]
wp=[w for w in words if 'p' in w]
print('f tokens',len(wf),'types',len(set(wf)))
print('p tokens',len(wp),'types',len(set(wp)))
print('f at word start', sum(1 for w in wf if w.startswith('f')))
print('p at word start', sum(1 for w in wp if w.startswith('p')))
print('sample f words', collections.Counter(wf).most_common(15))
print('sample p words', collections.Counter(wp).most_common(15))
