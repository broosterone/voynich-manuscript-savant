"""Minimal pandas shim: only read_csv(...).iterrows() is needed by Greshko's decrypt_naibbe.py."""
import csv

class _Frame:
    def __init__(self, rows): self._rows = rows
    def iterrows(self):
        for i, r in enumerate(self._rows):
            yield i, r

def read_csv(path, *args, **kwargs):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return _Frame(list(csv.DictReader(f)))
