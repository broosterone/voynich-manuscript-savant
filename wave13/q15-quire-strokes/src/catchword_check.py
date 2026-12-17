#!/usr/bin/env python3
"""Text-only part of Q15: could the strokes be a catchword?

A catchword repeats the first word(s) of the next page at the foot of the
previous page. We check the ZL3b transcription for any such repetition between
the last words of f8v and the first words of f9r, and between f24v and f25r.
"""
import re
import sys


def parse(path):
    pages = {}
    cur = None
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'^<(f[0-9]+[rv][0-9]?)\.([^>]+)>\s*(.*)$', line.strip())
        if m:
            cur = m.group(1)
            pages.setdefault(cur, []).append(m.group(3))
    return pages


def words(txt):
    txt = re.sub(r'<[^>]*>', ' ', txt)
    txt = re.sub(r'[^a-z@\- ]', ' ', txt)
    return [w for w in txt.split() if w]


def tail_head(pages, a, b):
    pa = [w for chunk in pages.get(a, []) for w in words(chunk)]
    pb = [w for chunk in pages.get(b, []) for w in words(chunk)]
    print(f'{a} last words: {pa[-8:]}')
    print(f'{b} first words: {pb[:8]}')
    for n in (1, 2, 3):
        if pa[-n:] and pb[:n] and pa[-n:] == pb[:n]:
            print(f'  MATCH {n}: {pa[-n:]}')
        elif pa[-n:] and any(pa[-n:] == pb[i:i+n] for i in range(min(5, len(pb)))):
            print(f'  MATCH {n} within first 5 words of {b}: {pa[-n:]}')
        else:
            print(f'  no {n}-word match')
    print()


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else '/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt'
    pages = parse(path)
    tail_head(pages, 'f8v', 'f9r')
    tail_head(pages, 'f24v', 'f25r')
