#!/usr/bin/env python3
"""Fetch plain text from Wikisource (rendered HTML) and strip it to text.

No third-party dependencies: urllib + html.parser.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "Voynich assault research (offline analysis; contact: local)"
API = "https://cs.wikisource.org/w/api.php"

SKIP_CLASSES = {"navigacePaP", "textinfo", "toc", "ws-noexport", "noprint",
                "header_notes", "license", "mw-editsection"}
BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "poem"}


class _Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip_stack = []   # list of tag names whose content is skipped
        self.tag_stack = []

    def _skipping(self):
        return bool(self.skip_stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = set((a.get("class") or "").split())
        if tag not in ("br", "img", "hr", "meta", "link", "input"):
            self.tag_stack.append(tag)
            if cls & SKIP_CLASSES:
                self.skip_stack.append(tag)
                return
        if self._skipping():
            return
        if tag in BLOCK:
            self.out.append("\n")
        if tag == "br":
            self.out.append("\n")

    def handle_endtag(self, tag):
        if self.skip_stack and tag == self.skip_stack[-1]:
            self.skip_stack.pop()
        if self.tag_stack and tag in self.tag_stack:
            while self.tag_stack and self.tag_stack.pop() != tag:
                pass
        if self._skipping():
            return
        if tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if self._skipping():
            return
        self.out.append(data)

    def text(self):
        t = "".join(self.out)
        t = re.sub(r"[ \t\r\f\v]+", " ", t)
        t = re.sub(r" ?\n ?", "\n", t)
        t = re.sub(r"\n{2,}", "\n", t)
        return t.strip()


def html_to_text(html: str) -> str:
    p = _Extractor()
    p.feed(html)
    return p.text()


def api(params: dict):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as fh:
        return json.load(fh)


def rendered_html(title: str) -> str:
    d = api({"action": "parse", "page": title, "prop": "text",
             "format": "json", "formatversion": "2"})
    if "parse" not in d:
        raise RuntimeError(f"cannot parse {title!r}: {d.get('error')}")
    return d["parse"]["text"]


def rendered_text(title: str) -> str:
    return html_to_text(rendered_html(title))


def subpage_links(index_title: str):
    """Links on an index page that are subpages of it, in page order, deduped."""
    html = rendered_html(index_title)
    pref = index_title.replace(" ", "_")
    links = re.findall(r'href="/wiki/([^"#?]+)"', html)
    out, seen = [], set()
    for raw in links:
        t = urllib.parse.unquote(raw).replace("_", " ")
        if t.startswith(index_title + "/") and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def natural_key(s: str):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]
