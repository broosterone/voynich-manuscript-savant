#!/usr/bin/env python3
"""D7 f116v lexicon audit.

For every word form in data/wordlist.csv:
  - Wiktionary (MediaWiki API): save wikitext, record language headings.
  - Perseus morphology (Latin): save HTML, record lemmas.
Raw responses go to data/lexicon/, summary to data/lexicon-results.csv.
"""
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "lexicon"
UA = "Mozilla/5.0 (X11; Linux x86_64) D7-voynich-research"


def get(url: str, tries: int = 3, timeout: int = 30) -> bytes | None:
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
            if b"Perseus is busy" in data and attempt < tries - 1:
                time.sleep(4)
                continue
            return data
        except Exception as exc:  # noqa: BLE001
            print(f"  attempt {attempt+1} failed: {exc}", file=sys.stderr)
            time.sleep(3)
    return None


def wikt_langs(wikitext: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"(?m)^==\s*([^=\n]+?)\s*==\s*$", wikitext)]


def perseus_lemmas(html: str) -> list[str]:
    return sorted(set(re.findall(r'<h3 class="lemma_header">\s*([^<]+?)\s*</h3>', html)))


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(DATA.joinpath("wordlist.csv").open()))
    out = []
    for i, row in enumerate(rows, 1):
        form = row["form"].strip()
        print(f"[{i}/{len(rows)}] {form}", file=sys.stderr)
        wl = "?"
        wikt_file = RAW / f"wikt-{form}.json"
        if not wikt_file.exists():
            url = ("https://en.wiktionary.org/w/api.php?action=parse&page="
                   + urllib.parse.quote(form)
                   + "&prop=wikitext&format=json&formatversion=2&redirects=1")
            data = get(url)
            if data:
                wikt_file.write_bytes(data)
            time.sleep(0.4)
        langs: list[str] = []
        if wikt_file.exists():
            try:
                payload = json.loads(wikt_file.read_text())
                if "parse" in payload:
                    langs = wikt_langs(payload["parse"]["wikitext"])
                elif "error" in payload:
                    langs = [f"ERROR:{payload['error'].get('code','')}"]
            except Exception:  # noqa: BLE001
                langs = ["PARSE_FAIL"]
        wl = "|".join(langs)

        pl = ""
        perseus_file = RAW / f"perseus-{form}.html"
        if not perseus_file.exists():
            url = ("https://www.perseus.tufts.edu/hopper/morph?l="
                   + urllib.parse.quote(form) + "&la=la")
            data = get(url)
            if data:
                perseus_file.write_bytes(data)
            time.sleep(0.5)
        if perseus_file.exists():
            pl = "|".join(perseus_lemmas(perseus_file.read_text(errors="replace")))

        out.append({"form": form, "line": row["line"], "lang_guess": row["lang_guess"],
                    "wikt_langs": wl, "perseus_lemmas": pl,
                    "sources": row["sources"], "notes": row["notes"]})
        with DATA.joinpath("lexicon-results.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]))
            w.writeheader()
            w.writerows(out)
    print("done", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
