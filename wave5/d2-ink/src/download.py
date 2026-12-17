#!/usr/bin/env python3
"""Download IIIF derivatives for the D2 ink-anomaly sample.

Read-only fetch from the Yale IIIF Image API 2 service described in the
shared manifest. Writes only inside this workstream folder.
"""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/manifest.json"
PLAN = os.path.join(ROOT, "data", "sample_plan.json")
IMG = os.path.join(ROOT, "data", "img")
CTRL = os.path.join(ROOT, "data", "controls")

# repeatability control pages (label -> derivative spec)
REPEAT = [("3r", "height1600"), ("45r", "height1600"), ("104r", "height1600")]
RES = [("17v", "width1200")]


def service_ids():
    m = json.load(open(MANIFEST))
    out = {}
    for i, c in enumerate(m["items"]):
        b = c["items"][0]["items"][0]["body"]
        out[i] = b["service"][0]["@id"]
    return out


def fetch(url, path, tries=4):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return os.path.getsize(path), "cached"
    last = None
    for a in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                data = r.read()
            with open(path, "wb") as f:
                f.write(data)
            return len(data), "ok"
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            time.sleep(2 + 3 * a)
    return 0, "FAIL " + str(last)


def main():
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(CTRL, exist_ok=True)
    svc = service_ids()
    plan = json.load(open(PLAN))
    rows = []
    for e in plan:
        i = e["canvas_index"]
        lab = e["label"]
        safe = lab.replace(" ", "_").replace("(", "").replace(")", "")
        path = os.path.join(IMG, f"{i:03d}_{safe}.jpg")
        url = svc[i] + "/full/1600,/0/default.jpg"
        size, st = fetch(url, path)
        print(f"{lab:14s} {st:6s} {size}", flush=True)
        rows.append({"canvas_index": i, "label": lab, "section": e["section"],
                     "file": os.path.relpath(path, ROOT), "bytes": size, "status": st})
    by_label = {e["label"]: e["canvas_index"] for e in plan}
    for lab, spec in REPEAT + RES:
        i = by_label[lab]
        if spec == "height1600":
            url = svc[i] + "/full/,1600/0/default.jpg"
        else:
            url = svc[i] + "/full/1200,/0/default.jpg"
        path = os.path.join(CTRL, f"{i:03d}_{lab}_{spec}.jpg")
        size, st = fetch(url, path)
        print(f"CONTROL {lab:10s} {spec:11s} {st:6s} {size}", flush=True)
        rows.append({"canvas_index": i, "label": lab, "section": "control",
                     "file": os.path.relpath(path, ROOT), "bytes": size, "status": st, "spec": spec})
    json.dump(rows, open(os.path.join(ROOT, "data", "download_index.json"), "w"), indent=1)
    ok = sum(1 for r in rows if r["status"] in ("ok", "cached"))
    print(f"DONE {ok}/{len(rows)}")


if __name__ == "__main__":
    main()
