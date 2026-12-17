"""Q54 audit: reproduce the word-cut statistics of the Codex 'autres decoupages' study.

Reads the shared ZL3b-n.txt transcription with the Codex reader (commun.py),
builds the same 10-line blocks, and reports for each cut (whole word, 2 pieces,
3 pieces):
  - number of symbols (piece types),
  - symbols kept at the >=20 occurrence threshold (as in the Codex study),
  - token coverage of kept symbols,
  - run lengths of consecutive kept symbols (the solver sees order-5 windows),
  - the number of order-5 windows available in the held-out (test) blocks.
Also reports the 3-piece vs 2-piece agreement (token share).

No file outside wave15/q54/ is modified.
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from commun import lire_ivtff
import decoupages as D

ZL = "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt"
OUT = os.path.join(HERE, "..", "data", "cuts_audit.json")


def blocs_lignes(lignes, taille=10):
    return [[w for l in lignes[i:i + taille] for w in l] for i in range(0, len(lignes), taille)]


def partage(blocs):
    return [b for i, b in enumerate(blocs) if i % 5 != 4], [b for i, b in enumerate(blocs) if i % 5 == 4]


def runs(seq, keep):
    """Run lengths of consecutive kept symbols in a symbol stream (-1 = word break)."""
    out = []
    n = 0
    for x in seq:
        if x in keep:
            n += 1
        else:
            if n:
                out.append(n)
            n = 0
    if n:
        out.append(n)
    return out


def windows5(seq, keep):
    """Number of order-5 windows fully inside kept runs (no word break)."""
    tot = 0
    n = 0
    for x in seq:
        if x in keep:
            n += 1
        else:
            tot += max(0, n - 4)
            n = 0
    tot += max(0, n - 4)
    return tot


def analyse(blocs_tr, blocs_te, segfn, seuil=20):
    compte = collections.Counter(w for b in blocs_tr + blocs_te for w in b if w)
    ana = segfn(compte)
    ids = {}
    tr, te = D.flux(blocs_tr, ana, ids), D.flux(blocs_te, ana, ids, figer=True)
    occ = collections.Counter(x for x in tr if x >= 0)
    gardes = {i for i, n in occ.items() if n >= seuil}
    n_tok = sum(1 for x in tr if x >= 0)
    cov = sum(1 for x in tr if x in gardes) / max(1, n_tok)
    r_te = runs(te, gardes)
    arites = collections.Counter(len(ana[w]) for w in compte for _ in range(compte[w]))
    return dict(symboles=len(ids), gardes=len(gardes), tokens=n_tok,
                couverture=round(cov, 4), arites={str(k): v for k, v in sorted(arites.items())},
                runs_te=collections.Counter(r_te).most_common(10),
                run_moyen_te=round(sum(r_te) / max(1, len(r_te)), 3),
                fenetres5_te=windows5(te, gardes))


def main():
    pages = lire_ivtff(ZL)
    res = {}
    for L in "AB":
        # Codex convention: one block per page (executer.sources / lancer.un).
        blocs = [[w for l in p["lignes"] for w in l] for p in pages if p["langue"] == L]
        tr, te = partage(blocs)
        for nom, fn in (("mot", D.seg_mot), ("deux", D.seg_deux), ("trois", D.seg_trois)):
            res[f"{L}|{nom}"] = analyse(tr, te, fn)
    # 3-piece vs 2-piece agreement on B tokens
    blocs = [[w for l in p["lignes"] for w in l] for p in pages if p["langue"] == "B"]
    compte = collections.Counter(w for b in blocs for w in b if w)
    a2, a3 = D.seg_deux(compte), D.seg_trois(compte)
    tot = sum(compte.values())
    diff_tok = sum(compte[w] for w in compte if [tuple(x) for x in a3[w]] != [tuple(x) for x in a2[w]])
    trois = sum(compte[w] for w in compte if len(a3[w]) == 3)
    res["B|accord_3_vs_2"] = dict(tokens=tot, tokens_differents=diff_tok,
                                 part_differente=round(diff_tok / tot, 4),
                                 tokens_3_morceaux=trois, part_3_morceaux=round(trois / tot, 4))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    for k, v in res.items():
        print(k, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
