"""Q50 C1: admissibility census for exact okchdy occurrences.

Criteria fixed in PRE-REGISTRATION.md:
  A1 exact token okchdy
  A2 simple Ln/Lt label (single-token locus, qualifier n or t)
  A3 concordant ZL/IT reading at the same page.locus
  A4 verified scan position (locus present in voisinage key.csv)
"""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ivtff import parse

CORPUS = Path('/home/one/.openclaw/workspace/tmp/voynich-2026-12-16')
ROOT = Path(__file__).resolve().parents[1]
TARGET = 'okchdy'


def collect(path):
    occ = {}
    for loc in parse(path):
        if TARGET in loc['tokens']:
            occ[loc['locus']] = {
                'locus': loc['locus'], 'type': loc['type'], 'qual': loc['qual'],
                'n_tokens': len(loc['tokens']), 'section': loc['section'],
                'exact_single': loc['tokens'] == [TARGET],
            }
    return occ


def main():
    zl = collect(CORPUS / 'ZL3b-n.txt')
    it = collect(CORPUS / 'IT2a-n.txt')
    key = {r['locus'] for r in csv.DictReader(open(ROOT / 'data/codex/key.csv'))}

    rows = []
    for locus in sorted(set(zl) | set(it)):
        z, i = zl.get(locus), it.get(locus)
        base = z or i
        a1 = True  # by construction: exact token present in at least one transcription
        a2 = bool(base['type'] == 'L' and base['qual'] in ('n', 't') and base['n_tokens'] == 1)
        a3 = bool(z and i)
        a4 = locus in key
        rows.append({
            'locus': locus, 'section': base['section'],
            'type': (base['type'] + base['qual']),
            'ZL': 'okchdy' if z else '', 'IT': 'okchdy' if i else '',
            'A1': int(a1), 'A2': int(a2), 'A3': int(a3), 'A4': int(a4),
            'admissible': int(a1 and a2 and a3 and a4),
        })
    out = ROOT / 'data/admissibility.csv'
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    adm = [r for r in rows if r['admissible']]
    summary = {
        'exact_loci_union': len(rows),
        'in_ZL': len(zl), 'in_IT': len(it),
        'A2_fail': sorted(r['locus'] for r in rows if not r['A2']),
        'A3_fail': sorted(r['locus'] for r in rows if not r['A3']),
        'A4_fail': sorted(r['locus'] for r in rows if not r['A4']),
        'admissible': [r['locus'] for r in adm],
        'decision': 'closed-positive' if len(adm) > 2 else 'closed-negative (blocked)',
    }
    json.dump(summary, open(ROOT / 'data/admissibility_summary.json', 'w'), indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
