import re, collections
def load_words(path):
    words=[]
    for ln in open(path, encoding='utf-8'):
        m=re.match(r'<f([^.]+)\.(\d+),([^>]*)>', ln)
        if not m: continue
        page, lineno, meta = m.group(1), int(m.group(2)), m.group(3)
        if 'P' not in meta.split(',')[0] and not meta.startswith('@P') and '+P' not in meta and '*P' not in meta and '=P' not in meta:
            pass
        body=ln.split('>',1)[1]
        body=re.sub(r'<[^>]*>','',body)
        body=re.sub(r'\{[^}]*\}','',body)
        body=re.sub(r'\[[^\]]*\]','',body)
        body=body.replace(',','.')
        for w in re.split(r'[.\s]+', body):
            if w: words.append((page,lineno,w))
    return words
words=load_words('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt')
cnt=collections.Counter(''.join(w for _,_,w in words))
print('total chars',sum(cnt.values()))
print(sorted(cnt.items(), key=lambda kv:-kv[1]))
