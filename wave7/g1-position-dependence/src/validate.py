"""Known-answer validation for the G1 method.

Two synthetic corpora with the real ZL line lengths and the real ZL
P(word | position):
  SYN-POS  : words drawn i.i.d. from P(w | position)  -> dependence is
             position-mediated by construction; the method must return
             share_cell ~ 0 (POSITION-MEDIATED).
  SYN-COPY : same positional draws, but word i+1 copies word i with
             probability 0.10 -> a position-independent copy dependence is
             added; the method must return share_cell clearly > 0.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from g1lib import Corpus, load_lines  # noqa: E402
from analyze import run  # noqa: E402

DATA = HERE.parent / "data"


def generate(corpus, copy_p, rng):
    per_pos = corpus.position_distributions(2)
    lines = []
    prev = None
    for li in range(corpus.n_lines):
        n = int(corpus.lengths[li])
        toks = []
        for i in range(n):
            from g1lib import position_class, PIDX
            p = PIDX[position_class(i, n)]
            if prev is not None and rng.random() < copy_p:
                w = prev
            else:
                vals, cum = per_pos[p]
                u = rng.random()
                k = min(int(np.searchsorted(cum, u, side="right")), len(vals) - 1)
                w = corpus.vocab[vals[k]]
            toks.append(w)
            prev = w
        lines.append(toks)
    return lines


def main():
    rng = np.random.default_rng(20261216)
    zl = Corpus(load_lines(DATA / "ZL3b-n.txt", "ZL"), "ZL")
    for name, cp in [("SYN-POS", 0.0), ("SYN-COPY", 0.10)]:
        lines = generate(zl, cp, rng)
        c = Corpus(lines, name)
        r = run(c, 5, n_shuffle=99, n_surrogate=99, n_cell=99)
        for level in ("word", "glyph"):
            d = r[level]
            base = d.get("delta_mi", d.get("delta_dep"))
            share = d["share_cell"]
            print(f"{name} {level}: delta={base:.4f} delta_cmi_cell={d['delta_cmi_cell']:.4f} "
                  f"share_cell={share if share is None else round(share, 3)} "
                  f"p_cell={d['p_cell']:.3f}", flush=True)


if __name__ == "__main__":
    main()
