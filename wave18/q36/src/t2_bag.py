#!/usr/bin/env python3
"""T2 (= C2a): the bag channel must carry the plaintext's word-order dependence.

G (b8 Markov gain) and raw lag-1 word MI on the surface and on the within-word
bag sequence. Under H, G(bag) >= G(plaintext) ~ G(language control), while
G(bag) <= G(surface) always. Usage:
    python3 t2_bag.py [CORPUS ...] [--n 15000]
Writes data/t2_results.json incrementally.
"""
import json
import os
import sys

from q36lib import (DATA, bag_strings, load_corpora, run_g, to_units,
                    truncate, word_mi_raw)

OUT = os.path.join(DATA, "t2_results.json")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = None
    for a in sys.argv[1:]:
        if a.startswith("--n"):
            n = int(a.split("=")[1]) if "=" in a else None
    if "--n" in sys.argv:
        n = int(sys.argv[sys.argv.index("--n") + 1])
        args = [a for a in args if a != str(n)]
    names = args or ["ZL", "IT", "LATIN", "ITALIAN", "HEBREW"]
    corp = load_corpora()
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT))
    for name in names:
        lines, kind = corp[name]
        if n:
            lines = truncate(lines, n)
        ul = to_units(lines, kind)
        surf = [" ".join(us) for ln in ul for us in ln]  # placeholder, not used
        surf_lines = [[("".join(us) if us else "_") for us in ln] for ln in ul]
        bag_lines = bag_strings(ul)
        key = name if not n else f"{name}@{n}"
        print(f"{key}: {sum(len(l) for l in surf_lines)} tokens", flush=True)
        gs = run_g(surf_lines)
        print(f"  surface G={gs['G']:.4f} +/- {gs['fold_G_se']:.4f}", flush=True)
        gb = run_g(bag_lines)
        print(f"  bag     G={gb['G']:.4f} +/- {gb['fold_G_se']:.4f}", flush=True)
        out[key] = {"n_tokens": sum(len(l) for l in surf_lines),
                    "surface": gs, "bag": gb,
                    "mi_surface": word_mi_raw(surf_lines),
                    "mi_bag": word_mi_raw(bag_lines)}
        with open(OUT, "w") as f:
            json.dump(out, f, indent=1)
    print("done")


if __name__ == "__main__":
    main()
