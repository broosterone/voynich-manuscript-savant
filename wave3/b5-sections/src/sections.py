"""Section assignment for the Voynich MS (B5).

S1 (primary): per-page section labels from the ZL transcription comments,
which follow the illustration classification used on voynich.nu.
S2 (sensitivity): contiguous folio ranges.
"""

import re

SRC = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"

SECTIONS = ["herbal", "astronomical", "cosmological", "biological",
            "pharmaceutical", "recipes"]
TEXTONLY = "textonly"


def _page_labels(path=SRC):
    labels = {}
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"^<([^>]+)>", line)
        if m and re.match(r"^f[0-9]+[rv]", m.group(1)) and "." not in m.group(1):
            cur = m.group(1)
            labels.setdefault(cur, [])
            continue
        if line.startswith("#") and cur is not None:
            labels[cur].append(line[1:].strip().lower())
    return labels


def _classify(comments):
    joined = " | ".join(comments)
    if "text only" in joined and "stars" in joined:
        return "recipes"
    if "text only" in joined:
        return TEXTONLY
    for key in ("herbal", "biological", "pharmaceutical", "cosmological"):
        if key in joined:
            return key
    if "astronomical" in joined or "astrological" in joined:
        return "astronomical"
    return None


def map_s1():
    """Primary map: content labels, with documented overrides for unlabelled pages."""
    labels = _page_labels()
    out = {}
    for page, comments in labels.items():
        sec = _classify(comments)
        if sec is None:
            folio = int(re.match(r"f([0-9]+)", page).group(1)) if re.match(r"f([0-9]+)", page) else None
            if folio is not None and 71 <= folio <= 73:
                sec = "astronomical"
            elif page == "f99v":
                sec = "pharmaceutical"
            elif page == "f116v":
                sec = TEXTONLY
            else:
                sec = None
        out[page] = sec
    out["fRos"] = "cosmological"
    return out


def map_s2():
    """Sensitivity map: contiguous folio ranges."""
    out = {}
    for page in _page_labels():
        m = re.match(r"f([0-9]+)", page)
        if not m:
            continue
        n = int(m.group(1))
        if n <= 66:
            sec = "herbal"
        elif n <= 73:
            sec = "astronomical"
        elif n <= 84:
            sec = "biological"
        elif n <= 86:
            sec = "cosmological"
        elif n <= 102:
            sec = "pharmaceutical"
        else:
            sec = "recipes"
        out[page] = sec
    out["fRos"] = "cosmological"
    return out


def folio_key(page):
    """Sort key for page ids like f1r, f67r1, fRos."""
    m = re.match(r"f([0-9]+)([rv])([0-9]*)$", page)
    if not m:
        return (10**6, 0, 0)
    return (int(m.group(1)), 0 if m.group(2) == "r" else 1, int(m.group(3) or 0))
