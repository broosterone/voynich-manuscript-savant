#!/usr/bin/env python3
"""Verify and count the anchor alternatives in the f116v readings table.

Inputs (data/): sources.csv, readings.csv, anchors.csv
Outputs (data/): anchor-support.csv, readings-summary.json

An anchor is an alternative reading of one position on one line, with a
semicolon-separated list of reading IDs claimed to support it. Matching is
on token sequences (a multi-word anchor must span consecutive tokens;
* and ? are wildcards inside one token). Every claim that does not match is
reported as FAILED, never silently dropped.
"""
import csv
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')


def norm(s):
    s = s.lower()
    s = s.replace('{gap}', ' ')
    s = s.replace('{8a}', 'a').replace('{96}', 'u').replace('{87}', 'c')
    s = s.replace('š', 's').replace('ò', 'o').replace('¡', 'r')
    s = s.replace('‡', '').replace('–', '').replace('^', '')
    s = s.replace('[', '').replace(']', '')
    s = re.sub(r'\.{2,}', '?', s)
    s = re.sub(r'[.+,()\-]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def tok_re(tok):
    out = []
    for ch in tok:
        if ch == '*':
            out.append('.*')
        elif ch == '?':
            out.append('.')
        else:
            out.append(re.escape(ch))
    return re.compile('^' + ''.join(out) + '$')


def matches(alt, reading):
    a = norm(alt).split()
    r = norm(reading).split()
    if not a:
        return False
    for i in range(len(r) - len(a) + 1):
        if all(tok_re(a[j]).match(r[i + j]) for j in range(len(a))):
            return True
    return False


def main():
    with open(os.path.join(DATA, 'readings.csv'), encoding='utf-8') as fh:
        readings = {r['id']: r for r in csv.DictReader(fh)}
    with open(os.path.join(DATA, 'sources.csv'), encoding='utf-8') as fh:
        sources = {r['source_id']: r for r in csv.DictReader(fh)}
    with open(os.path.join(DATA, 'anchors.csv'), encoding='utf-8') as fh:
        anchors = list(csv.DictReader(fh))

    for r in readings.values():
        r['norm'] = norm(r['reading'])

    rows = []
    failures = []
    for a in anchors:
        support = [s for s in a['claimed_support'].split(';') if s]
        verified = []
        for rid in support:
            if rid not in readings:
                failures.append(dict(anchor=a['anchor_id'], reading=rid, reason='unknown id'))
                continue
            if matches(a['alternative'], readings[rid]['reading']):
                verified.append(rid)
            else:
                failures.append(dict(anchor=a['anchor_id'], reading=rid,
                                     reason='no match', alternative=a['alternative'],
                                     reading_text=readings[rid]['reading'],
                                     normalised=readings[rid]['norm']))
        rows.append(dict(anchor_id=a['anchor_id'], line=a['line'], position=a['position'],
                         alternative=a['alternative'], n_support=len(verified),
                         support=';'.join(verified), claimed=len(support),
                         verified='yes' if len(verified) == len(support) else 'no'))

    with open(os.path.join(DATA, 'anchor-support.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['anchor_id', 'line', 'position', 'alternative',
                                          'n_support', 'support', 'claimed', 'verified'])
        w.writeheader()
        w.writerows(rows)

    by_line = {}
    for line in ['L0', 'L1', 'L2', 'L3']:
        rs = [r for r in readings.values() if r['line'] == line]
        srcs = sorted({r['source_id'] for r in rs})
        by_line[line] = dict(
            readings=len(rs),
            distinct_normalised=len({r['norm'] for r in rs}),
            sources=srcs,
            by_source={s: sum(1 for r in rs if r['source_id'] == s) for s in srcs},
        )

    controls = dict(
        positive_oror_in_S1_08=matches('oror', readings['S1-08']['reading']),
        positive_sheey_in_S1_08=matches('sheey', readings['S1-08']['reading']),
        negative_zwickelbromm_hits=sum(1 for r in readings.values()
                                      if matches('zwickelbromm', r['reading'])),
    )

    multi = [r for r in rows if r['n_support'] >= 2]
    single = [r for r in rows if r['n_support'] == 1]
    zero = [r for r in rows if r['n_support'] == 0]
    summary = dict(
        sources=len(sources),
        readings_total=len(readings),
        by_line=by_line,
        anchors_total=len(rows),
        anchors_with_2plus_support=len(multi),
        anchors_with_1_support=len(single),
        anchors_with_0_support=len(zero),
        anchor_claim_failures=failures,
        controls=controls,
        strongest=[r['anchor_id'] + ':' + r['alternative'] + '=' + str(r['n_support'])
                   for r in sorted(multi, key=lambda x: -x['n_support'])],
    )
    with open(os.path.join(DATA, 'readings-summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
