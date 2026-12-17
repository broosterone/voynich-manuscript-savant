#!/usr/bin/env python3
"""Fetch the pre-registered D6 sample at native resolution from the Yale IIIF service."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
MANIFEST = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/manifest.json"

SAMPLE = [(6, "3r"), (79, "40v"), (120, "67r"), (122, "68r"), (128, "71r"), (133, "73v"),
          (135, "75v"), (149, "82v"), (167, "93v"), (171, "95v"), (184, "104r"), (204, "116r")]

def service_url(manifest, idx):
    c = manifest["items"][idx]
    body = c["items"][0]["items"][0]["body"]
    return body["service"][0]["@id"], body["width"], body["height"]

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("cached", path)
        return
    print("GET", url, "->", os.path.basename(path), flush=True)
    subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "--max-time", "300", "-o", path + ".part", url], check=True)
    os.replace(path + ".part", path)

def main():
    m = json.load(open(MANIFEST))
    index = {}
    for idx, label in SAMPLE:
        svc, w, h = service_url(m, idx)
        name = f"{idx:03d}_{label}.jpg"
        path = os.path.join(DATA, "img", name)
        fetch(f"{svc}/full/full/0/default.jpg", path)
        index[name] = {"canvas_index": idx, "label": label, "service": svc,
                       "native_width": w, "native_height": h, "bytes": os.path.getsize(path)}
    # C1 repeat: 3r via a different IIIF request form that also yields native size
    svc, w, h = service_url(m, 6)
    fetch(f"{svc}/full/max/0/default.jpg", os.path.join(DATA, "controls", "006_3r_full_max.jpg"))
    # C5 half-native width control on 67r
    svc, w, h = service_url(m, 120)
    fetch(f"{svc}/full/{w//2},/0/default.jpg", os.path.join(DATA, "controls", "120_67r_halfwidth.jpg"))
    json.dump(index, open(os.path.join(DATA, "download_index.json"), "w"), indent=1)
    print("done", len(index), "pages")

if __name__ == "__main__":
    main()
