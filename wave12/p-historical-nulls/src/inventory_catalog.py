#!/usr/bin/env python3
"""Inventory Project Gutenberg catalog holdings for the languages of interest."""
import csv
import sys

CAT = "data/raw/pg_catalog.csv"


def rows(lang):
    with open(CAT, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["Type"] != "Text":
                continue
            if lang in [x.strip() for x in r["Language"].split(";")]:
                yield r


def main():
    lang = sys.argv[1]
    pat = sys.argv[2].lower() if len(sys.argv) > 2 else ""
    n = 0
    for r in rows(lang):
        blob = (r["Title"] + " " + r["Authors"] + " " + r["Subjects"]).lower()
        if pat and pat not in blob:
            continue
        n += 1
        print(r["Text#"], "|", r["Issued"][:4], "|", r["Title"][:95], "|", r["Authors"][:45])
    print("TOTAL", n, file=sys.stderr)


if __name__ == "__main__":
    main()
