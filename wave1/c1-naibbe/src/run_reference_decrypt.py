#!/usr/bin/env python3
"""Run Greshko's published decrypt_naibbe.py unmodified, via a pandas shim."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "shim"))      # minimal pandas
sys.path.insert(0, os.path.join(ROOT, "data"))       # decrypt_naibbe.py

import decrypt_naibbe as ref

def main(inp, outp):
    glyph_df = ref.pd.read_csv(os.path.join(ROOT, "data", "naibbe_tables.csv"))
    u, p, s, w = ref.build_reverse_mappings(glyph_df)
    with open(inp, encoding="utf-8") as fin, open(outp, "w", encoding="utf-8") as fout:
        for line in fin:
            fout.write(ref.decrypt_naibbe_line(line, u, p, s, w, basic=True) + "\n")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
