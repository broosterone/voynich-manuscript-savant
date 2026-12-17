#!/usr/bin/env python3
"""Find the A6 press story in Google News RSS results.

Used 2026-12-16 on data/google-news-other-voynich.xml, fetched from
https://news.google.com/rss/search?q=%22other+Voynich+manuscript%22
"""
import sys
import xml.etree.ElementTree as ET

path = sys.argv[1] if len(sys.argv) > 1 else "data/google-news-other-voynich.xml"
for item in ET.parse(path).getroot().iter("item"):
    print(item.findtext("pubDate") or "")
    print(item.findtext("title") or "")
    print(item.findtext("link") or "")
    print("---")
