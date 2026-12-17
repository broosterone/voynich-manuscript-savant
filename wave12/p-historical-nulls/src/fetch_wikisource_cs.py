#!/usr/bin/env python3
"""Fetch the Czech Wikisource texts used by the historical null suite.

Bible books are fetched as rendered HTML (their text is transcluded from the
PDF); multi-page literary works are fetched in one batched export request
and their wikitext is cleaned locally.  Retries with backoff on HTTP 429.

Saves one plain-text file per work in data/raw/wikisource/.
"""
from __future__ import annotations

import re
import sys
import time
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wstext  # noqa: E402

OUT = HERE.parent / "data" / "raw" / "wikisource"

BIBLE_PAGES = ["Bible kralická (1918)/Genesis", "Bible kralická (1918)/Exodus",
               "Bible kralická (1918)/Leviticus"]

INDEX_WORKS = {
    "cs_komensky_labyrint": "Labyrint světa a ráj srdce",
    "cs_dalimil": "Dalimil",
}


def with_retry(fn, tries=6, base=4.0):
    for i in range(tries):
        try:
            return fn()
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or i == tries - 1:
                raise
            wait = base * (2 ** i)
            print(f"429, waiting {wait:.0f}s", file=sys.stderr)
            time.sleep(wait)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(base * (2 ** i))


def clean_wikitext(t: str) -> str:
    # templates (nested, innermost first)
    for _ in range(20):
        t2 = re.sub(r"\{\{[^{}]*\}\}", "", t)
        if t2 == t:
            break
        t = t2
    # tables and tags
    t = re.sub(r"\{\|.*?\|\}", "", t, flags=re.S)
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    # links [[target|label]] / [[target]]
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    # external links [url label]
    t = re.sub(r"\[[a-zA-Z]+://[^\s\]]+\s*([^\]]*)\]", r"\1", t)
    # bold/italic
    t = re.sub(r"'{2,}", "", t)
    # headings / lists / tables leftovers
    t = re.sub(r"^[=#*:;].*$", "", t, flags=re.M)
    t = t.replace("__NOTOC__", "").replace("__NOEDITSECTION__", "")
    return t


def bible_text():
    parts = []
    for title in BIBLE_PAGES:
        html = with_retry(lambda: wstext.rendered_html(title))
        m = re.search(r"<h2", html)
        body = html[m.start():] if m else html
        parts.append(wstext.html_to_text(body))
        time.sleep(3)
    return "\n".join(parts)


def export_wikitext(titles):
    import urllib.parse
    import urllib.request
    url = "https://cs.wikisource.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "export": "1", "exportnowrap": "1",
        "titles": "|".join(titles), "format": "json", "formatversion": "2"})

    def grab():
        req = urllib.request.Request(url, headers={"User-Agent": wstext.UA})
        with urllib.request.urlopen(req, timeout=120) as fh:
            return fh.read().decode("utf-8")

    xml = with_retry(grab)
    root = ET.fromstring(xml)
    ns = {"mw": "http://www.mediawiki.org/xml/export-0.11/"}
    pages = []
    for page in root.findall("mw:page", ns):
        title = page.findtext("mw:title", default="", namespaces=ns)
        text_el = page.find("mw:revision/mw:text", ns)
        pages.append((title, text_el.text if text_el is not None and text_el.text else ""))
    pages.sort(key=lambda tp: wstext.natural_key(tp[0]))
    return pages


def multipage_text(index_title: str):
    links = with_retry(lambda: wstext.subpage_links(index_title))
    links.sort(key=wstext.natural_key)
    parts = []
    for i in range(0, len(links), 40):
        batch = links[i:i + 40]
        for title, wt in export_wikitext(batch):
            parts.append(clean_wikitext(wt))
        time.sleep(3)
    print(f"{index_title}: {len(parts)}/{len(links)} pages", file=sys.stderr)
    return "\n".join(parts)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    texts = {"cs_bible_kralicka": bible_text()}
    for key, title in INDEX_WORKS.items():
        texts[key] = multipage_text(title)
    for key, text in texts.items():
        path = OUT / (key + ".txt")
        path.write_text(text, encoding="utf-8")
        print(key, len(text), "chars", len(text.split()), "space tokens")


if __name__ == "__main__":
    main()
