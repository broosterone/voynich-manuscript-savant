"""Q54: run the Codex annealing solver on a word cut (witness first, then Voynich).

Faithful reuse of the Codex pipeline (commun.py, decoupages.py, essai.py,
solveur.cpp) with a local Latin order-5 model built from Caesar BG I-VIII.
The witness plaintext is Pliny 16 + Augustine (absent from the LM), and the
witness is always built on the ZL inventory of the section, as in
research/2026-12-08-message-ou-generateur/lancer.py.

usage: run_cut_solver.py <mot|deux|trois|signes> [--force] [--shuffle SEED] [--transcription ZL|IT]
"""
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from commun import LETTRES, lire_ivtff, normaliser
import decoupages as D
import essai as E
import mycuts
D.SEG["force3"] = mycuts.seg_force3

RACINE = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TRANS = {"ZL": "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt",
         "IT": "/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt"}
WORK = os.path.join(HERE, "..", "data", "solverWork")
SOLVEUR = os.path.join(WORK, "solveur")
LM = os.path.join(WORK, "latin.bin")
PLINY = os.path.join(RACINE, "wave1/c1-naibbe/data/nathist_book16.txt")
AUGUSTIN = os.path.join(RACINE, "wave4/b7-paragraphs/data/augustine_confessiones_latin.txt")


def blocs_voynich(section, trans="ZL"):
    pages = lire_ivtff(TRANS[trans])
    return [[w for l in p["lignes"] for w in l] for p in pages if p["langue"] == section]


def partage(blocs):
    return ([b for i, b in enumerate(blocs) if i % 5 != 4],
            [b for i, b in enumerate(blocs) if i % 5 == 4])


def melanger(blocs, graine):
    r = random.Random(graine)
    out = []
    for b in blocs:
        b = list(b)
        r.shuffle(b)
        out.append(b)
    return out


def un(blocs, vrai, segfn, seuil=20):
    tr, te = partage(blocs)
    r = D.essai(SOLVEUR, LM, tr, te, segfn, seuil=seuil)
    b = r["res"][0]
    o = dict(test_bits=b["test_bits"], train_bits=b["train_bits"], symboles=r["n_symboles"],
             gardes=len(r["gardes"]), fenetres_test=b["test_fenetres"], lettres_train=b["N"],
             graines=[(j["graine"], j["train_bits"], j["test_bits"]) for j in r["res"]])
    d = D.decoder(te, r["ana"], r["ids"], b["cle"], r["gardes"])
    if vrai is not None:
        _, vte = partage(vrai)
        p = [(a, v) for x, y in zip(d, vte) for a, v in zip(x, y) if v != "?"]
        lus = [(a, v) for a, v in p if "?" not in a]
        o["mots_exacts_parmi_lus"] = round(sum(a == v for a, v in lus) / max(1, len(lus)), 4)
        o["part_lue"] = round(len(lus) / max(1, len(p)), 3)
    o["extrait"] = " ".join(d[0][:25])
    return o


def main():
    cut = sys.argv[1]
    force = "--force" in sys.argv
    shuffle = None
    if "--shuffle" in sys.argv:
        shuffle = int(sys.argv[sys.argv.index("--shuffle") + 1])
    trans = "ZL"
    if "--transcription" in sys.argv:
        trans = sys.argv[sys.argv.index("--transcription") + 1]
    wcut = cut
    if "--witness-cut" in sys.argv:
        wcut = sys.argv[sys.argv.index("--witness-cut") + 1]
    E.GRAINES = tuple(range(1, int(os.environ.get("Q54_SEEDS", "6")) + 1))
    E.BALAYAGES = int(os.environ.get("Q54_SWEEPS", "1000"))
    segfn = D.SEG[cut]
    uni = np.fromfile(LM, dtype=np.float32, count=len(LETTRES))
    clair = normaliser(open(PLINY, encoding="utf-8", errors="ignore").read()) + \
            normaliser(open(AUGUSTIN, encoding="utf-8", errors="ignore").read())
    blocs_temoignage = blocs_voynich("B", "ZL")
    blocs = blocs_voynich("B", trans)
    if shuffle is not None:
        blocs = melanger(blocs, shuffle)
    t0 = time.time()
    res = dict(cut=cut, section="B", seuil=20, graines=list(E.GRAINES), balayages=E.BALAYAGES,
               shuffle=shuffle, transcription=trans, witness_cut=wcut)
    wb, vrai = D.fabriquer(blocs_temoignage, clair, uni, D.SEG[wcut], 20261213)
    res["temoin"] = un(wb, vrai, segfn)
    print("temoin", json.dumps({k: v for k, v in res["temoin"].items() if k != "graines"}), flush=True)
    if res["temoin"]["mots_exacts_parmi_lus"] >= 0.80 or force:
        res["voynich"] = un(blocs, None, segfn)
        print("voynich", json.dumps({k: v for k, v in res["voynich"].items() if k != "graines"}), flush=True)
    res["secondes"] = round(time.time() - t0, 1)
    os.makedirs(os.path.join(HERE, "..", "data"), exist_ok=True)
    suf = ("" if trans == "ZL" else "_" + trans) + ("" if wcut == cut else "_wit" + wcut) + ("" if shuffle is None else f"_shuf{shuffle}")
    out = os.path.join(HERE, "..", "data", f"solver_{cut}_{E.BALAYAGES}{suf}.json")
    json.dump(res, open(out, "w"), indent=1)
    print("saved", out)


if __name__ == "__main__":
    main()
