#!/usr/bin/env python3
"""HEAD every advertised Yale 'Full size original' TIFF endpoint and tally statuses."""
import json, subprocess, concurrent.futures, collections, sys, os

MAN = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/manifest.json"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "yale_tiff_status.tsv")

items = json.load(open(MAN))["items"]
rows = []
for c in items:
    body = c["items"][0]["items"][0]["body"]
    label = c["label"]["none"][0]
    image_id = body["id"].split("/iiif/2/")[1].split("/")[0]
    rows.append((label, image_id))

def head(row):
    label, image_id = row
    url = f"https://collections.library.yale.edu/download/tiff/{image_id}"
    p = subprocess.run(["curl", "-sIL", "--max-time", "30", "-o", "/dev/null",
                        "-w", "%{http_code}", url], capture_output=True, text=True)
    return label, image_id, p.stdout.strip()

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(head, rows))

with open(OUT, "w") as f:
    for label, image_id, code in res:
        f.write(f"{label}\t{image_id}\t{code}\n")
print(collections.Counter(code for _, _, code in res))
