import sys, collections, json
sys.path.insert(0, 'src')
import ivtff

SHARED = '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16'

for name, fn in [('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')]:
    doc = ivtff.parse_file(f'{SHARED}/{fn}', name)
    n_lines = n_marks = n_ends = 0
    mid_marks = mid_ends = 0
    meta_at_mark = collections.Counter()
    meta_prefix = collections.Counter()
    mark_without_end = 0
    state = 'out'
    seq_problems = []
    for page in doc['page_order']:
        for lineno, rec in sorted(doc['pages'][page]['lines'].items()):
            n_lines += 1
            text = rec['raw']
            # locate <%> and <$> positions in raw text
            ms = [i for i in range(len(text)) if text.startswith('<%>', i)]
            es = [i for i in range(len(text)) if text.startswith('<$>', i)]
            body_start = text.find('>') + 1
            meta = rec['meta']
            meta_prefix[meta[0] if meta else '?'] += 1
            if ms:
                n_marks += len(ms)
                mid_marks += sum(1 for i in ms if i > body_start + 1)
                meta_at_mark[meta] += 1
                if state == 'in': seq_problems.append((page, lineno, 'start inside'))
                state = 'in'
            if es:
                n_ends += len(es)
                mid_ends += sum(1 for i in es if i < len(text) - 3)
                if state == 'out': seq_problems.append((page, lineno, 'end outside'))
                state = 'out'
    print(name, 'lines', n_lines, 'marks', n_marks, 'ends', n_ends,
          'marks mid-line', mid_marks, 'ends mid-line', mid_ends,
          'seq problems', len(seq_problems), 'unclosed at EOF', state)
    print('  meta at mark lines (top 12):', meta_at_mark.most_common(12))
    print('  meta prefix counts:', meta_prefix.most_common())
    if seq_problems[:5]: print('  examples:', seq_problems[:5])
