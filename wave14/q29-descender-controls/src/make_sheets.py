#!/usr/bin/env python3
"""Fetch IIIF region crops for the pre-registered sample and render gridded sheets."""
import csv, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
CROPS = os.path.join(DATA, "crops")
SHEETS = os.path.join(DATA, "sheets")
os.makedirs(CROPS, exist_ok=True)
os.makedirs(SHEETS, exist_ok=True)
ZOOM = 4
MARGIN = dict(left=130, top=105, right=15, bottom=15)

def fetch(row):
    loc, oid = row["loc"], row["oid"]
    x0, y0, x1, y1 = (int(row[k]) for k in ("x0", "y0", "x1", "y1"))
    W, H = int(row["img_w"]), int(row["img_h"])
    rx0 = max(0, x0 - MARGIN["left"]); ry0 = max(0, y0 - MARGIN["top"])
    rx1 = min(W, x1 + MARGIN["right"]); ry1 = min(H, y1 + MARGIN["bottom"])
    path = os.path.join(CROPS, loc + ".jpg")
    if not os.path.exists(path):
        url = f"https://collections.library.yale.edu/iiif/2/{oid}/{rx0},{ry0},{rx1-rx0},{ry1-ry0}/full/0/default.jpg"
        subprocess.run(["curl", "-sS", "-m", "60", "-o", path, url], check=True)
    im = Image.open(path).convert("L")
    assert im.size == (rx1 - rx0, ry1 - ry0), (loc, im.size, (rx1-rx0, ry1-ry0))
    return im, (rx0, ry0, rx1, ry1), (x0, y0, x1, y1)

def grid_panel(im, origin, box, caption):
    rx0, ry0, rx1, ry1 = origin
    big = im.resize((im.width * ZOOM, im.height * ZOOM), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(big)
    font = ImageFont.load_default(size=14)
    # box of the group in crop coords
    bx0, by0, bx1, by1 = (box[0]-rx0, box[1]-ry0, box[2]-rx0, box[3]-ry0)
    d.rectangle([bx0*ZOOM, by0*ZOOM, bx1*ZOOM, by1*ZOOM], outline=(220, 60, 60), width=2)
    for x in range(rx0 - rx0 % 10, rx1 + 1, 10):
        cx = (x - rx0) * ZOOM
        thick = x % 50 == 0
        d.line([cx, 0, cx, big.height], fill=(150, 150, 220) if thick else (215, 215, 235), width=2 if thick else 1)
        if thick:
            d.text((cx + 2, 2), str(x), fill=(40, 40, 160), font=font)
            d.text((cx + 2, big.height - 18), str(x), fill=(40, 40, 160), font=font)
    for y in range(ry0 - ry0 % 50, ry1 + 1, 50):
        cy = (y - ry0) * ZOOM
        d.line([0, cy, big.width, cy], fill=(200, 220, 200), width=1)
        d.text((2, cy + 1), str(y), fill=(40, 120, 40), font=font)
    cap = Image.new("RGB", (big.width, 22), (255, 255, 255))
    ImageDraw.Draw(cap).text((4, 3), caption, fill=(0, 0, 0), font=font)
    out = Image.new("RGB", (big.width, big.height + 22), (255, 255, 255))
    out.paste(cap, (0, 0)); out.paste(big, (0, 22))
    return out

def main(which):
    rows = list(csv.DictReader(open(os.path.join(DATA, "sample.csv"))))
    rows.sort(key=lambda r: r["loc"])
    if which != "all":
        rows = [rows[int(which)]]
    panels = []
    for r in rows:
        im, origin, box = fetch(r)
        cap = f"{r['loc']}  EVA={r['eva']}  oid={r['oid']}  origin=({origin[0]},{origin[1]})  box=({box[0]},{box[1]},{box[2]},{box[3]})"
        panels.append(grid_panel(im, origin, box, cap))
    # one sheet per panel for now (large, readable); sheets of 3 later if readable
    for i, p in enumerate(panels):
        out = os.path.join(SHEETS, rows[i]["loc"] + ".png")
        p.save(out)
        print(out, p.size)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
