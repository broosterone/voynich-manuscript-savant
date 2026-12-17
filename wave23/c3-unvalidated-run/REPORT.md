# C3 - Unvalidated solver run on the Voynich manuscript (ZL3b-n)

**Status: descriptive only. The solver failed its calibration; this run was
made anyway at the project lead's explicit request. Nothing here validates a
reading.**

## Résumé (français)

Le solveur non supervisé C2, qui a échoué à sa calibration sur un contrôle
latin chiffré avec Naibbe (précision par jeton 0,035 pour un seuil de 0,60 ;
précision par caractère 0,228 pour un seuil de 0,80), a été appliqué au
manuscrit de Voynich (MS 408, transcription EVA ZL3b-n) à la demande explicite
du responsable du projet, puis à un null où les caractères de chaque jeton ont
été mélangés aléatoirement. Avec le budget identique à la calibration
(300 fusions BPE, 3 redémarrages, 5 tours EM, graine 20261216, α = 0,2), le
meilleur redémarrage obtient un score LM de −151 902 sur le manuscrit contre
−251 241 sur le null. La correspondance atome→lettre est instable : seuls
0,9 % des atomes reçoivent la même lettre majoritaire dans les trois
redémarrages (accord moyen par paire : 5,7 %), et 253 atomes « confiants »
(p > 0,9) se voient attribuer des lettres différentes selon le redémarrage.
Par lettre, le texte décodé n'est pas plus latin que le null (−2,85 contre
−2,77 nats/lettre ; le latin de référence est à −2,41). Les fréquences de
lettres décodées sont massivement rejetées contre le latin (χ² = 9 417,
ddl = 24). La fraction de jetons « attestés » (96,9 %) est presque entièrement
expliquée par la brièveté des jetons décodés (plancher aléatoire à longueur
égale : 95,0 %). Puisque le solveur a échoué à sa calibration, aucun de ces
chiffres ne peut valider une lecture : ils sont purement descriptifs.

## 1. Context and question

The C2 solver (`wave2/c2-solver`) is an unsupervised BPE + hard-EM
segmentation/substitution solver. On its pre-registered Naibbe calibration it
scored: held-out token accuracy **0.035** (bar 0.60), character accuracy
**0.228** (bar 0.80) - **NOT VALIDATED**. Per its own pre-registration it was
therefore never to be applied to ZL3b-n. The project lead has explicitly asked
to apply it anyway and see the actual result. This report does exactly that
and treats every number as descriptive.

## 2. Data

- **Manuscript**: ZL3b-n.txt (Beinecke MS 408, EVA), parsed with the project
  IVTFF parser (paragraph-type lines, clean `[a-z]+` tokens, >= 2 tokens per
  line): **4,103 lines, 34,754 tokens, 173,333 EVA characters**
  (`data/ZL3b_tokens.txt`).
- **Latin LM**: the same `latin_lm.txt` as C2 (Cicero, *In Catilinam*,
  Gutenberg #39355, 1,256 lines / 12,280 words), copied unchanged
  (sha256 `d03309ee...`).
- **Shuffled-Voynich null**: every token's characters randomly permuted
  within the token (seed 20261216), preserving line lengths, token lengths
  and the exact character multiset (`data/ZL3b_shuffled_tokens.txt`).

## 3. Method

- `src/solver.py` is a **byte-identical copy** of the C2 solver
  (sha256 `fa1d28644ac4310c13c0cd6370219e2e4061e67eb8a510e5d66a5169ef843dae`).
- Budget: `--merges 300 --restarts 3 --rounds 5 --seed 20261216`,
  α = 0.2, beam width 16, `reseg_rounds = 2` - the settings that reproduce
  the published calibration metrics **exactly**
  (lm_score −30580.2633959375, restart scores
  [−30580.2633959375, −31078.347280094564, −34258.130088629194], token
  accuracy 0.03548525010688328; reproduced in `results/repro_eval/`).
  Note: the C2 PRE-REGISTRATION text describes `reseg_rounds = 1`, but the
  CLI default (and the actual calibration run) is 2; the reproduced
  configuration is used.
- `src/run_capture.py` runs the same search loop verbatim (same RNG calls
  and order), only adding serialization of per-restart state (`q`,
  scores, decoded text). It was verified to reproduce the CLI metrics
  exactly on the calibration eval split before use.
- Pre-registration of the descriptive metrics: `PRE-REGISTRATION.md`
  (sha256 `2d95b8ef245fc9bba471c14e28793b43dd65497715eef4e3b4bd11de07e425c0`),
  written before the manuscript run.

## 4. Recovered mapping (atom -> letter)

From the best restart (restart 1) of the manuscript run; full table in
`results/mapping.tsv` (325 atoms, columns: atom, top letter, top probability,
top letter per restart r0/r1/r2).

- **325 BPE atoms** (same atom count as the null, as expected from the
  preserved character multiset), mapped onto only **18 of the 26 Latin
  letters**.
- Strong homophony: atoms per letter range from 1 (`f`) to 44 (`i`), with
  `e`:38, `t`:33, `s`:32, `u`:29, `m`:22, `a`/`o`:18, `r`:17, `n`:14,
  `c`/`d`/`l`:12, `p`:9, `q`:6, `v`:5, `b`:3. Letters never used:
  g, h, j, k, w, x, y, z.
- The mapping is **not stable at all** (see §5). Example rows:

```
atom  letter  prob   r0 r1 r2
ol    s       0.997  a  s  t
y     d       0.996  a  d  i
o     s       0.995  a  s  t
d     a       0.995  a  a  m
or    e       0.995  a  e  e
daiin p       0.995  a  p  t
```

## 5. Stability across the 3 restarts

For every atom, the top letter (`argmax q`) per restart:

| measure | manuscript | shuffled null |
|---|---|---|
| atoms with same top letter in all 3 restarts | **0.9 %** | 1.2 % |
| mean pairwise agreement (r0-r1, r0-r2, r1-r2) | **5.7 %** (6.8 / 3.7 / 6.8) | 7.0 % (7.4 / 6.8 / 6.8) |
| atoms with q_max > 0.9 (per restart) | 258 / 260 / 254 | 316 / 313 / 315 |
| atoms confident (> 0.9) in >= 2 restarts with **different** letters | **253** | 313 |

The solver is individually confident (mean max probability 0.93) but the
restarts agree on almost nothing: the solution is an arbitrary, unstable
optimum. Restart scores (in order r0/r1/r2): manuscript
[−166,961, **−151,902**, −153,524]; null
[−276,551, **−251,241**, −258,121]. The frequency-initialised restart 0 is
the worst on the manuscript; the spread between restarts is only ~1-10 %.

## 6. Decoded sample (20 evenly spaced lines)

Line numbers index `data/ZL3b_tokens.txt` (1-based), not manuscript loci.

```
    1  nummdsiumctdupidmci
  217  tsutcetccrmmua
  433  sippsts
  649  utiiuptdpcaui
  865  loundtaaaui
 1080  dimsnuuss
 1296  rnmtia
 1512  toncimommdiici
 1728  nmrdreoetresuta
 1944  essostrsri
 2160  rntasesotpspsp
 2376  iimimen
 2592  eutauuliatetp
 2808  iottmsmdeuteal
 3024  drrmressuatd
 3239  sumstmoddiameapcd
 3455  tmimirnmspips
 3671  itnisiitspit
 3887  tuqqauuiu
 4103  mtepupitm
```

## 7. Descriptive statistics vs Latin

| metric | manuscript | shuffled null | Gellius Latin (reference) |
|---|---|---|---|
| decoded letters | 53,251 | 90,692 | 26,330 |
| M4 mean token length | 1.53 | 2.61 | 5.69 |
| M1 letter-frequency χ² (df 24) | 9,417 | 14,987 | 218 |
| M1 p-value | ~0 | ~0 | 3.8e-33 |
| M3 LM log-prob per letter (5-gram) | −2.853 | −2.770 | −2.407 |
| M5 bigram coverage vs Latin | 0.984 | 0.986 | 0.998 |
| M2 attested-token fraction | 0.969 | 0.802 | 0.607 |
| M2 chance floor at equal token lengths | 0.950 | 0.741 | - |

Reading:

- **Letter frequencies** are nowhere near Latin (χ² = 9,417 on 24 df). The
  Latin reference itself is far from the Cicero LM (χ² = 218), so the test is
  over-sensitive to author/genre, but the manuscript is ~43x worse than that
  reference and worse than the null.
- **Per-letter LM fit**: the manuscript decoding (−2.85 nats/letter) is
  *worse* than the shuffled null (−2.77) and far worse than Latin (−2.41).
  The solver does not find a more Latin-like solution for the real text than
  for shuffled text.
- **M2 "valid Latin-ish" tokens** (96.9 %) is almost fully explained by the
  extreme brevity of the decoded tokens: random strings of the same lengths
  drawn from Latin unigram frequencies already score 95.0 %. The metric is
  therefore uninformative here (as pre-registered, it is reported without
  post-hoc thresholds).
- The null is a sanity check, not a competing decipherment: it has no
  linguistic structure by construction.

## 8. What these numbers cannot mean

Since the solver failed its Naibbe calibration (token accuracy 0.035 vs
0.60; character accuracy 0.228 vs 0.80), **none of the numbers above can
validate a reading, a language, or an atom-to-letter key**. The manuscript is
unlike the calibration text in ways this solver was never shown to handle,
and the calibration failure says the method cannot recover even a known
homophonic Latin plaintext. The run is reported because it was explicitly
requested; its only interpretable content is negative and diagnostic: the
solver produces confident but mutually contradictory, unstable mappings on
both the manuscript and a shuffled null, and its decoded manuscript text is
not more Latin-like than the null.

## 9. Limitations

- No ground truth exists for the Voynich text, so accuracy, mapping
  correctness and stability can only be measured internally (restarts).
- The stability measure is agreement of `argmax` letters; full `q`
  distributions are saved (`results/*/q_restarts.npz`) for further inspection.
- M2 is strongly length-dependent (documented above with chance floors).
- One shuffled-null construction (within-token permutation) was used, as
  pre-registered; other nulls could behave differently.
- The Latin LM is small and in-sample for the Latin reference text used for
  M1/M5 (Gellius is out-of-sample for the LM but from the same calibrations;
  it is a descriptive yardstick, not a matching corpus).

## 10. Files and reproduction

```
src/solver.py            identical C2 solver (sha256 fa1d2864...)
src/run_capture.py       same search loop + per-restart capture
src/build_manuscript.py   ZL3b-n -> data/ZL3b_tokens.txt
src/make_null.py          within-token shuffle null
src/stats.py              pre-registered metrics M1-M5 + stability
src/supplementary.py      chance floors, confidence-vs-disagreement
src/extract.py            20-line sample + mapping.tsv
src/ivtff.py              project IVTFF parser (copied)
data/                     latin_lm.txt, ZL3b_tokens.txt, ZL3b_shuffled_tokens.txt
results/
  repro_eval/            exact reproduction of C2 calibration metrics
  repro_eval_capture/    driver verification against the CLI
  manuscript/            decoded.txt, metrics.json, restarts.json, q_restarts.npz,
                         token_letters.json
  null/                  same for the shuffled null
  stats.json             all pre-registered metrics
  supplementary.json     supplementary descriptives
  mapping.tsv            atom -> letter mapping (best restart)
  decoded_sample.json    20-line decoded sample
```

```bash
python3 src/build_manuscript.py
python3 src/make_null.py
python3 src/run_capture.py --cipher data/ZL3b_tokens.txt --lm-text data/latin_lm.txt \
  --outdir results/manuscript --merges 300 --restarts 3 --rounds 5 \
  --seed 20261216 --reseg-rounds 2
python3 src/run_capture.py --cipher data/ZL3b_shuffled_tokens.txt --lm-text data/latin_lm.txt \
  --outdir results/null --merges 300 --restarts 3 --rounds 5 \
  --seed 20261216 --reseg-rounds 2
python3 src/stats.py
python3 src/supplementary.py
python3 src/extract.py
```
