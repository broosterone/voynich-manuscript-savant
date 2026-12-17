#!/usr/bin/env python3
"""Re-parse saved raw responses from data/lexicon/ into data/lexicon-results.csv.

Fixes the Perseus pattern: the morphology page uses <div class="lemma_header">.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "lexicon"


def wikt_langs(path: Path) -> str:
    if not path.exists() or path.stat().st_size == 0:
        return "NO_FILE"
    try:
        payload = json.loads(path.read_text())
    except Exception:  # noqa: BLE001
        return "PARSE_FAIL"
    if "error" in payload:
        return "ERROR:" + payload["error"].get("code", "")
    wt = payload["parse"]["wikitext"]
    return "|".join(m.group(1).strip() for m in re.finditer(r"(?m)^==\s*([^=\n]+?)\s*==\s*$", wt))


def perseus_lemmas(path: Path) -> str:
    if not path.exists() or path.stat().st_size == 0:
        return "NO_FILE"
    html = path.read_text(errors="replace")
    if "Perseus is busy" in html:
        return "SERVER_BUSY"
    return "|".join(sorted(set(re.findall(
        r'<div class="lemma_header">\s*([^<]+?)\s*</div>', html))))


def main() -> int:
    rows = list(csv.DictReader(DATA.joinpath("wordlist.csv").open()))
    out = []
    for row in rows:
        form = row["form"].strip()
        out.append({"form": form, "line": row["line"], "lang_guess": row["lang_guess"],
                    "wikt_langs": wikt_langs(RAW / f"wikt-{form}.json"),
                    "perseus_lemmas": perseus_lemmas(RAW / f"perseus-{form}.html"),
                    "sources": row["sources"], "notes": row["notes"]})
    with DATA.joinpath("lexicon-results.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"summarised {len(out)} forms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
