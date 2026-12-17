#!/usr/bin/env python3
"""Render the OpenAlex abstract (inverted index) of the Rohonc Codex paper.

Used 2026-12-16 on data/openalex-rohonc.json, fetched from
https://api.openalex.org/works/doi:10.1080/01611194.2026.2711207
"""
import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "data/openalex-rohonc.json"
d = json.load(open(path))
inv = d.get("abstract_inverted_index") or {}
pos = {}
for word, idxs in inv.items():
    for i in idxs:
        pos[i] = word
print(" ".join(pos[i] for i in sorted(pos)))
