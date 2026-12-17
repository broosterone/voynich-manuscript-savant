import csv, collections, statistics
rows = list(csv.DictReader(open('/home/one/.openclaw/workspace/projects/voynich-assault-2026-12-16/wave1/c1-naibbe/data/naibbe_tables.csv', encoding='utf-8-sig')))
print('rows', len(rows), 'first', rows[0])
by_state = collections.defaultdict(list)
for r in rows:
    code, g = r['code'], r['glyphs']
    state = code.split('_')[0]
    by_state[state].append((code, g))
for st, items in by_state.items():
    print(st, len(items), 'unique glyphs:', len(set(g for _, g in items)))
states = {st: set(g for _, g in items) for st, items in by_state.items()}
for a in states:
    for b in states:
        if a < b:
            print('overlap', a, b, len(states[a] & states[b]))
for st, items in by_state.items():
    cnt = collections.Counter(g for _, g in items)
    d = {g: c for g, c in cnt.items() if c > 1}
    print(st, 'dups within state:', len(d), list(d.items())[:5])
lens = [len(g) for r in rows for g in [r['glyphs']]]
print('len min/max/median', min(lens), max(lens), statistics.median(lens), sorted(collections.Counter(lens).items()))
print('chars', sorted(set(''.join(r['glyphs'] for r in rows))))
