#!/usr/bin/env python3
"""List entries of a public Google Drive folder by parsing the embedded _DRIVE_ivd JSON."""
import re, json, codecs, sys, subprocess

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

def fetch(url):
    return subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, url],
                          capture_output=True, text=True, check=True).stdout

def folder_entries(folder_id):
    html = fetch(f"https://drive.google.com/drive/folders/{folder_id}")
    m = re.search(r"window\['_DRIVE_ivd'\]\s*=\s*'([^']*)'", html)
    if not m:
        raise RuntimeError("no _DRIVE_ivd in page for " + folder_id)
    data = json.loads(codecs.decode(m.group(1), "unicode_escape"))
    out = []
    for e in data[0]:
        out.append({
            "id": e[0],
            "name": e[2],
            "mime": e[3],
            "size": e[13] if isinstance(e[13], int) else None,
        })
    return out

def walk(folder_id, prefix="", depth=0, acc=None):
    if acc is None:
        acc = []
    for e in folder_entries(folder_id):
        path = prefix + "/" + e["name"] if prefix else e["name"]
        acc.append({**e, "path": path})
        if e["mime"] == "application/vnd.google-apps.folder" and depth < 2:
            walk(e["id"], path, depth + 1, acc)
    return acc

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig"
    print(json.dumps(walk(root), indent=1))
