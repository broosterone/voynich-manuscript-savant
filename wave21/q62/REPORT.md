# Q62 - Whole-set re-read before another gesture (fabrication procedure)

Workstream Q62, folder `wave21/q62/`. Date 2026-12-17. No decipherment claim: no
word of the manuscript is assigned a meaning anywhere below.

## Résumé (français)

Q62 demande s'il faut relire l'ensemble des mesures avant d'ajouter un geste au modèle
de fabrication sans message du dépôt Codex, et ce que cette relecture donne. Nous
reproduisons exactement les neuf comptes d'écarts publiés, puis nous relisons les
treize mesures sur toutes les évaluations à trente tirages. Sur les pages B, aucun
geste ajouté après la version 3 ne passe une règle d'admission jointe : un seul
passage sur six, et c'est un réglage, pas un geste. Treize mesures ont été ouvertes
pour onze fermées, et la version finale fait onze écarts contre neuf en version 3.
Sur les pages A, aucune version ne bat les sept écarts de la version 3. Les écarts
qui restent portent sur la forme des mots (part de formes uniques, formes existantes,
mots existants, entropie) : exactement ce que nos propres générateurs sans message
(Schwartz C5, remplissage de lignes H1) ne reproduisent pas non plus. Deux
expériences indépendantes de gestes (partie II) le confirment : copier le mot voisin
ne ferme pas la dépendance entre mots voisins et coûte l'économie des types ;
accorder le début du mot avec la fin du précédent la ferme, mais au prix du
vocabulaire. Conclusion : la recommandation de Q62 est confirmée ; la relecture de
l'ensemble condamne les gestes supplémentaires tant que la formation des mots n'est
pas modélisée autrement, et aucun progrès ultérieur ne peut venir du texte seul avec
la même famille de procédés.

## Question

Q62 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md` (from `docs/PISTES.md`,
*Procédé de fabrication*): *have the whole set re-read before adding another gesture
to the no-message model*. The Codex PISTES line ends: "Suite conseillée : faire
relire l'ensemble avant d'ajouter un geste."

The question is about method, not about a hidden meaning: (i) is a joint re-read of
the whole measure set the right admission rule for a new gesture, and (ii) what does
the re-read of the published sequence actually show?

## Material

All from the Codex repository `alxbouchard/voynich-research`, folder
`research/2026-12-19-fabrication/` (main tree fetched 2026-12-17, read-only; per-file
URLs in `data/SOURCES.json`): `RAPPORT.md`, `PROTOCOLE.md`, `batterie.py`,
`fabriquer4.py`, `REFERENCES.json`, `INTERVALLES.json`, `INTERVALLES2.json`,
`FORMES.json`, `BRUIT.json` and the `EVALUATION*.json` files of versions 1-7
(30 draws each from the noise study on, 3 seeds before). Our own input:
`wave2/e1-bounds/src/vstats.py` (same code in `wave8/h1-line-filling/src/`),
`wave8/h1-line-filling/src/h1lib.py`, `wave8/h1-line-filling/src/ivtff.py`,
`tmp/voynich-2026-12-16/ZL3b-n.txt`, and the reports of `wave3/c5-schwartz` and
`wave8/h1-line-filling`.

## Method

See `PRE-REGISTRATION.md` for the definitions fixed before any computation. In
short: a measure is a **gap** when the manuscript ZL value is outside the range of
the 30 draws published for that version and page group (the Codex rule); residuals
are standardized by max(SD of draws, 5 % of the manuscript value); the 13 measures
are split into an **order family** (7) and a **vocabulary family** (6); and a new
gesture version is **admissible** only if it lowers the gap count, opens no measure
that was in range, and does not worsen the other page group by more than 1.

## Part I - whole-set re-read of the Codex sequence

### Control: the published counts are reproduced exactly

Our parser recomputes the gap sets from the raw published draws. All 9 counts
printed in the Codex RAPPORT are reproduced exactly (P1 confirmed): v3 B 9;
v3 tuned on noise B 8; v4 (first scoring) B 10; v4 (corrected scoring) B 7; v4 on A
without retuning 10; v4 on A tuned 9; v3 A 7; v7 A 8; v7 B 11. Beyond the printed
counts, every gap flag recorded in the `bilan` of the 11 thirty-draw evaluation
files (143 measure flags) is also reproduced exactly, and the manuscript references
agree with `REFERENCES.json` where they overlap.

### The whole set, version by version (30 draws, group B)

| version | gaps | measures out of range |
|---|---:|---|
| v3 | 9 | neighbours, start, end, types/word, unique, length, entropy, existing words, existing forms |
| v3 tuned on noise | 8 | neighbours, start, end, types/word, unique, length, entropy, existing forms |
| v4 (first scoring) | 10 | repetition, neighbours, end, repeated runs, sense, types/word, unique, entropy, existing words, existing forms |
| v4 (corrected scoring) | 7 | repetition, types/word, unique, length, entropy, existing words, existing forms |
| v5 | 10 | repetition, neighbours, start, repeated runs, types/word, unique, length, entropy, existing words, existing forms |
| v6 | 10 | repetition, neighbours, end, repeated runs, sense, types/word, unique, entropy, existing words |
| v7 | 11 | repetition, neighbours, start, end, vertical, repeated runs, types/word, unique, length, entropy, existing forms |

Group A: v3 7, v4 without retuning 10, v4 tuned 9, v5 9, v6 9, v7 8. The 3-seed
versions (weak range rule, not comparable): v1 B 9 of 11 plus the two form measures
(0.62 and 0.18 against targets 0.66-0.99 and 0.32-0.48), v2 B 10 of 13, v3 B 11 of 13.

The gap count depends on the number of draws (a 3-seed range is narrower than a
30-draw range); only the 30-draw rows are compared below.

### Flips: every gesture trades measures

| transition | gaps | closed | opened |
|---|---|---|---|
| v3 -> v3 tuned | 9 -> 8 | existing words | - |
| v3 tuned -> v4 | 8 -> 10 | start, length | existing words, repetition, sense, repeated runs |
| v4 -> v4 corrected | 10 -> 7 | end, neighbours, sense, repeated runs | length |
| v4 corrected -> v5 | 7 -> 10 | - | start, neighbours, repeated runs |
| v5 -> v6 | 10 -> 10 | start, length | end, sense |
| v6 -> v7 | 10 -> 11 | existing words, sense | vertical, start, length |

Totals over the B chain: 11 closes for 13 opens (P2 confirmed: 5 of 6 transitions
open at least one measure). The gap count ends at 11, above the 9 of v3 (P3
confirmed).

### Residual geometry

| version | norm^2 of standardized residual | vocabulary share |
|---|---:|---:|
| v3 | 102.4 | 0.57 |
| v3 tuned | 278.8 | 0.06 |
| v4 | 172.9 | 0.20 |
| v4 corrected | 62.8 | 0.72 |
| v5 | 92.8 | 0.47 |
| v6 | 221.9 | 0.14 |
| v7 | 174.3 | 0.09 |

Cosine between successive residual vectors: v3|v4 0.49, v4|v4 corrected 0.49,
v4 corrected|v6 0.36, v6|v7 0.79, v3|v7 0.05. Gap-set overlap (Jaccard) between
consecutive versions is 0.89, 0.50, 0.55, 0.70, 0.67, 0.62: the sets are related but
keep moving. Count of measures within 1 SD of the manuscript (exploratory): v3 5,
v3 tuned 6, v4 4, v4 corrected 9, v5 4, v6 5, v7 4 of 13 - one isolated good point
(v4 corrected), not a converging sequence.

The pre-registered P4 (vocabulary share >= 0.5 in every version after v3, and cosine
v4b|v6 >= 0.5) is **falsified** in both parts: only v4 corrected is dominated by
the vocabulary at 0.72, and the direction is not stable. The honest reading is
stronger than predicted: the gestures do not converge toward the manuscript, they
move the model around it.

Exploratory (not pre-registered): the effective dimensionality (participation
ratio) of the 30-draw noise is 8.8 (v3), 7.2 (v4 corrected), 7.9 (v7) out of 13
measures, so the 13 measures are not 13 independent tests - but the gap sets are
still far from one-dimensional.

### Persistence of one family

`part_mots_uniques` is a gap in every version of group B - the 7 versions with 30
draws and the 3-seed versions v1 and v2 (9/9): P5 confirmed (my pre-registration said
v1 lacked the measure; it does measure it, and the result holds a fortiori). All 6
vocabulary measures are gaps in at least 5 of the 7 B versions, against 2 of 7 order
measures (repetition and end-of-line): P5 confirmed. In the last version, 7 of the 8
gaps on A and 7 of the 11 on B are shared - five of them vocabulary measures.

### A/B transfer

Version 4 with B settings gives 10 gaps on A, against 7 for v3 (P6 confirmed:
>= 7 + 2) and 9 for v4 tuned on A (P6 confirmed). No version beats v3's 7 gaps on A.

### Admissibility

| transition | lowers gaps | opens none | other group | admissible |
|---|---|---|---|---|
| v3 -> v3 tuned (re-tuning) | yes | yes | n/a | **yes** |
| v3 tuned -> v4 | no | no | no | no |
| v4 -> v4 corrected (re-tuning, post-hoc scoring) | yes | no | no | no |
| v4 corrected -> v5 | no | no | yes | no |
| v5 -> v6 | no | no | yes | no |
| v6 -> v7 | no | no | yes | no |

One transition of six is admissible and it is a re-tuning, not a gesture (P7
confirmed: at most one). All five gesture steps fail.

### Pre-registered predictions, Part I

| # | prediction | outcome |
|---|---|---|
| P1 | 8/9 printed counts reproduced | confirmed (9/9) |
| P2 | >= 3 of 6 transitions open a measure; >= 4 opens | confirmed (5 of 6; 13 opens) |
| P3 | gaps(v7 B) >= gaps(v3 B) | confirmed (11 >= 9) |
| P4 | vocabulary share >= 0.5 everywhere after v3; cosine(v4b, v6) >= 0.5 | **falsified** (1 of 6; cosine 0.36) |
| P5 | unique share a gap in every B version; >= 4 of 6 vocabulary and <= 3 of 7 order measures in >= 5 versions | confirmed (9/9; 6/6 and 2/7) |
| P6 | v4 on A >= v3 on A + 2; v4 on A > v4 tuned on A | confirmed (10 >= 9; 10 > 9) |
| P7 | at most 1 of 6 transitions admissible | confirmed (1 of 6) |

## Part II - gestures on the ZL lexicon: what one gesture can and cannot close

Independent of the Codex procedure: our own generator (H1 machinery) starts from
the ZL prose lines and their clean lexicon (4,130 lines, 35,075 tokens) and adds one
gesture at a time. Five seeds per setting, S_dep with 999 within-line permutations.
Manuscript references computed with the same code on the same lines: S_dep 0.1853,
hapax 0.6899, tokens/types 4.8313, repetition ratio 1.2929 (Codex 1.35 with its own
page unit), register V 0.1128.

### IIa. Adjacent copy (P8-P11)

At each token, with probability p, copy the previous word with small edits
(substitution 0.2, insertion/deletion 0.05 each).

| p | S_dep (bits) | hapax | tokens/types | repetition | register V | existing forms |
|---|---:|---:|---:|---:|---:|---:|
| 0 | -0.0017 | 0.397 | 6.84 | 0.905 | 0.016 | 1.000 |
| 0.02 | -0.0019 | 0.441 | 6.41 | 0.896 | 0.016 | 0.989 |
| 0.05 | -0.0021 | 0.491 | 5.87 | 0.886 | 0.016 | 0.973 |
| 0.08 | -0.0019 | 0.532 | 5.45 | 0.875 | 0.020 | 0.957 |
| 0.12 | -0.0006 | 0.580 | **4.91** | 0.858 | 0.021 | 0.933 |
| 0.20 | +0.0022 | 0.648 | 4.12 | 0.811 | 0.028 | 0.885 |
| 0.40 | +0.0111 | 0.727 | 2.98 | 0.717 | 0.053 | 0.759 |
| **ZL** | **0.1853** | **0.690** | **4.83** | **1.293** | **0.113** | 0.992 |

- P8: control at p = 0 confirmed (-0.0017 in [-0.01, 0.01]); the effect at p = 0.4
  (>= 0.3 bits) is **falsified**: 0.0111.
- P9 (S_dep >= 0.17 at some p <= 0.12): **falsified** - no setting reaches 0.17.
- P10: not evaluated (no p*).
- P11 (no joint solution): confirmed, but **vacuous**, since S_dep never approaches
  the target.

The copy gesture is the one aimed at the word-to-word link, and it does not touch
the last-to-first edge coupling: 40 % near-copies give 0.011 bits, seventeen times
below the manuscript. What it does move is the type economy: tokens/types crosses
the manuscript value near p = 0.13, while the repetition ratio falls away from 1.29
to 0.72 and the hapax share rises from 0.40 to 0.73. At the one point where the
type economy matches (p = 0.12), S_dep is zero. The measures respond independently,
each to its own lever - not jointly.

### IIb. Boundary agreement (addendum 1, P12-P15)

With probability q, replace the first glyph of a non-initial token by a glyph drawn
from the empirical ZL distribution P(first glyph | last glyph of previous word).

| q | S_dep (bits) | hapax | tokens/types | repetition | register V | existing forms |
|---|---:|---:|---:|---:|---:|---:|
| 0 | -0.0020 | 0.395 | 6.88 | 0.910 | 0.014 | 1.000 |
| 0.1 | +0.0024 | 0.477 | 5.82 | 0.927 | 0.017 | 0.961 |
| 0.25 | +0.0155 | 0.539 | 4.98 | 0.958 | 0.016 | 0.901 |
| 0.5 | +0.0562 | 0.597 | 4.24 | 1.008 | 0.019 | 0.802 |
| 1.0 | **+0.2214** | 0.654 | **3.64** | 1.107 | 0.024 | **0.600** |
| **ZL** | **0.1853** | **0.690** | **4.83** | **1.293** | **0.113** | 0.992 |

- P12: control confirmed (-0.0020); q = 1 >= 0.12 bits confirmed (0.2214).
- P13: S_dep increases with q, Spearman 1.0 - confirmed. The dose is roughly
  quadratic in q as MI must be: q = 0.5 gives 0.056 against 0.046 predicted by a
  pure q^2 scaling of 0.185.
- P14: at q = 1, tokens/types 3.64 <= 4.60 and existing forms 0.600 < 0.75 - confirmed.
- P15 (no q with S_dep in [0.17, 0.19] and hapax <= 0.72 and tokens/types >= 4.69):
  confirmed. The only q near the S_dep target is q = 1, where the type economy is
  already destroyed; at q = 0.5, S_dep is still 30 % of the target while tokens/types
  has fallen to 4.24.

At q = 1, 82 % of non-initial first glyphs are rewritten (measured on the ZL
conditional table before the run): the boundary coupling is bought by replacing most
word beginnings with something incompatible with the rest of the word. Only 60 % of
tokens remain forms of the manuscript vocabulary.

## What Q62 comes to

**The recommendation is right, and the whole-set re-read says stop.**

1. **On the published sequence (Part I).** Of six version transitions, one is
   admissible under the joint rule - and it is a re-tuning. Every gesture after v3
   either raises the gap count or opens as many measures as it closes (13 opens for
   11 closes). The final version is worse on B than v3 (11 vs 9) and no version
   beats v3 on A (best 8 vs 7). The one good point (v4 corrected, 7 gaps, 9/13
   measures within 1 SD) is a re-scored re-tuning, and it is not reproduced in A
   (9 gaps there).
2. **The persistent family is vocabulary shape.** Unique forms, existing forms,
   existing words, forms per word, next-sign entropy: the same measures resist in
   every version, in both page groups, and in the two independent no-message generators
   of our earlier waves - C5 (Schwartz procedure: S_dep -0.003 vs 0.18, hapax 0.53 vs
   0.69) and H1 (line-filling: register 0.017 vs 0.113, S_dep <= 0 vs 0.186).
3. **One gesture closes one measure (Part II).** Copying the neighbour does not
   create edge dependence (0.011 at p = 0.4) but collapses the type economy;
   boundary agreement does create it (0.22 at q = 1) but destroys the vocabulary.
   No setting of either gesture brings the 13-measure profile closer as a whole.

**What is missing.** (a) A word-formation model that produces many rare forms that
are still well-formed - the Codex forms study itself concludes that its grid makes
too many ill-formed rare forms or too few rare forms, never both. (b) A page group
large enough to validate: A is ~11k words and several of its measures are unusable
across draws (repeated runs 0.9-34). (c) The tuning journals: `RECHERCHE*.json` are
stubs and the search logs were not kept, so the parameter search itself cannot be
audited - only its published outcome sequence.

**Why no further progress from text alone.** In this generator family the
remaining gaps are mutually constraining: each gesture is a lever on one measure
set, and the residual rotates rather than shrinks (cosine v3|v7 = 0.05). The measures
that remain are about the shape of the vocabulary, which aggregate text statistics
do not identify: many different formation rules produce the same flat statistics,
and choosing among them needs an external constraint. This is the same conclusion
our Q58 workstream reached for codebook-vs-fabrication: what separates them must
come from outside the text. A further gesture without such a constraint would be
tuned-but-not-validated, exactly what Q62 warns against.

## Limitations

- The version sequence is not a controlled experiment: settings, seeds, scoring
  and model all change between versions; the flips mix gesture effects, re-tuning and
  seed noise. What is solid is the direction of the whole chain, not each step.
- The 13 measures were chosen by the Codex project; our families (order/vocabulary)
  are our own classification.
- `|d|^2` and the vocabulary share depend on the SD of each measure over 30 draws;
  they are descriptive, not decisive probabilities. P4 failed and the gap sets, not
  the magnitudes, are what support the vocabulary reading.
- The Codex tuning journals were not kept, so the search itself cannot be audited.
- Part II uses our own generator, not the Codex procedure; it tests the general
  phenomenon, not that procedure's exact parameters. The copy edit model and the
  agreement table are our choices, fixed in the pre-registration.
- The ZL reference values of Part II are computed on prose lines only (35,075
  tokens): tokens/types 4.83 against the canonical 4.79, hapax 0.690 against 0.693.

## Files

- `PRE-REGISTRATION.md` - definitions, thresholds, predictions and addendum 1,
  written before the computations; deviations are logged there.
- `src/reread.py` - Part I; `data/reread_results.json`, `data/reread_summary.txt`.
- `src/adjacent_copy.py` - Part II; `data/adjacent_copy.json`, `data/adjacent_copy.log`.
- `src/codex_batterie.py`, `src/codex_fabriquer4.py` - the Codex code, fetched unchanged.
- `data/` - the Codex JSONs and documents fetched read-only (`data/README.md`,
  `data/SOURCES.json`), and our results.
