#!/usr/bin/env python3
"""Summarize the Beinecke IIIF manifest for MS 408 (213 canvases)."""
import json, re, sys, os

MAN = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/manifest.json"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "yale_inventory.json")

m = json.load(open(MAN))
rows = []
for c in m["items"]:
    body = c["items"][0]["items"][0]["body"]
    rows.append({
        "label": c["label"]["none"][0],
        "image_id": body["id"].split("/iiif/2/")[1].split("/")[0],
        "image_url": body["id"],
        "width": c["width"],
        "height": c["height"],
    })

fol = [r for r in rows if not re.match(r"^\[.*\]$", r["label"])]
covers = [r for r in rows if re.match(r"^\[.*\]$", r["label"])]
summary = {
    "manifest": "https://collections.library.yale.edu/manifests/2002046",
    "catalog": "https://collections.library.yale.edu/catalog/2002046",
    "pdf": "https://collections.library.yale.edu/pdfs/2002046.pdf",
    "canvases": len(rows),
    "folio_like_canvases": len(fol),
    "cover_binding_canvases": len(covers),
    "total_pixels": sum(r["width"] * r["height"] for r in rows),
    "min_width": min(r["width"] for r in rows),
    "max_width": max(r["width"] for r in rows),
    "min_height": min(r["height"] for r in rows),
    "max_height": max(r["height"] for r in rows),
    "iiif_profile": "Image API 2, level2; JPEG and TIFF output",
}
json.dump(summary, open(OUT, "w"), indent=1)
print(json.dumps(summary, indent=1))
