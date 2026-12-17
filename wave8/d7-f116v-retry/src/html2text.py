#!/usr/bin/env python3
"""Minimal HTML to text converter (stdlib only) for the Voynich Ninja page.

Keeps block structure (p, br, div, li, pre, code) as newlines, drops
script/style, decodes entities.
"""
import argparse
import html
import re
from html.parser import HTMLParser

SKIP = {'script', 'style', 'head'}
BLOCK = {'p', 'div', 'br', 'li', 'tr', 'pre', 'code', 'blockquote', 'h1', 'h2', 'h3', 'h4'}


class T(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK:
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK:
            self.out.append('\n')

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('html_file')
    ap.add_argument('out_file')
    args = ap.parse_args()
    with open(args.html_file, encoding='utf-8', errors='replace') as fh:
        raw = fh.read()
    p = T()
    p.feed(raw)
    txt = ''.join(p.out)
    txt = html.unescape(txt)
    txt = re.sub(r'[ \t]+\n', '\n', txt)
    txt = re.sub(r'\n{3,}', '\n\n', txt)
    with open(args.out_file, 'w', encoding='utf-8') as fh:
        fh.write(txt)
    print(f'{args.out_file}: {len(txt)} chars')


if __name__ == '__main__':
    main()
