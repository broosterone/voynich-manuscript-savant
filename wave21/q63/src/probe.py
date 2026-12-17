import json
p = '/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave3/c4-battery/data/corpora_full.json'
d = json.load(open(p))
print(type(d), list(d)[:12] if isinstance(d, dict) else len(d))
if isinstance(d, dict):
    for k, v in d.items():
        if isinstance(v, dict):
            print(k, 'dict', list(v)[:6])
        elif isinstance(v, list):
            print(k, 'list', len(v), repr(v[0])[:100] if v else '')
        else:
            print(k, type(v), str(v)[:100])
