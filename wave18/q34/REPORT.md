# Q34 - Independently verifiable grouping rules for inflections - REPORT

Workstream Q34, wave 18, Voynich assault, 2026-12-17.
Folder: `wave18/q34/`. Pre-registration: `PRE-REGISTRATION.md` (written before any target
statistic of this workstream was computed; it records that the S129 published numbers had been
read, and that none of the class-based extension numbers had been).
Controlled investigation of the Voynich manuscript (Beinecke MS 408). **No decipherment, no
translation.** Every form is an unread string.

## Résumé (français)

La question Q34 exige qu'une lecture supposant des flexions fournisse une règle de regroupement
vérifiable indépendamment avant d'interpréter les mots. Nous l'opérationalisons sur l'étude 129 du
projet parallèle (deux qualités binaires codées par 2+2 formes à l'ouverture de 95 faces
botaniques). En étendant son test exhaustif à des classes définies par une règle fixée d'avance
(suffixes de 1 à 3 signes, radicaux, préfixes, composantes à distance d'édition 1), toute règle
dépasse le seuil de 48 faces couvertes, mais un regroupement aléatoire de même granularité
atteint des valeurs comparables (moyennes 38 à 95 selon la règle). La seule règle qui bat son témoin apparié en échantillon (radicaux)
perd sa spécificité sous un témoin stratifié par fréquence et ne prédit pas les faces tenues à
l'écart (p >= 0,71). Aucune règle interne au texte n'est donc vérifiable comme morphologique :
il manque une ancre externe (langue connue, gloss ou texte parallèle).

## 1. Question and source

Q34 from the open-questions map, source `docs/PISTES.md` ("Après l'étude 129"):

> S129: a reading that supposes inflections must provide an independently verifiable grouping
> rule before the words are interpreted.

S129 (*Une plante, deux qualités*, 2026-12-15, `research/2026-12-15-formule-des-simples/`)
tested a necessary condition for a herbal reading: on at least half of 95 botanical faces
(IT strict, hand 1, class A), the first twelve prose groups should contain both binary quality
axes (hot/cold, dry/humid), each axis coded by two distinct words out of two possible ones
(2+2 stable codes). Even allowing the best lexicon to be chosen after seeing all faces, the
maximum was **20/95** against a pre-registered threshold of **48**. Its own scope section
admits that a quality *included in a termination*, a *combined notation*, *several inflections*
or notices beginning elsewhere escape the test. Q34 asks what grouping rule for such variants
would have to look like to be verifiable independently of the reading it serves.

This report asks the operational question: **if a reading may group word forms into classes by
a fixed text-internal rule before interpreting them, does the S129 test become passable, and is
the grouping distinguishable from an arbitrary grouping of the same granularity?**

## 2. What "independently verifiable" has to mean

A grouping rule G is a function from word forms to classes, fixed before the interpretation.
For G to *verify* an inflectional reading independently, it must satisfy at least:

1. **Explicitness**: G is a deterministic algorithm on the text alone (no meaning, no
   interpretation-dependent choices).
2. **Held-out prediction**: a grouping chosen on one part of the corpus must predict the other
   part without refitting (S129's own predictive protocol is the model: both permutation tests
   p <= 0.005).
3. **Specificity**: the result must not be matched by arbitrary groupings of the same
   granularity, nor by controls known not to have the target structure (homophone repertoires,
   template generators).
4. **Stability**: the same rule must give the same grouping in independent transcriptions
   (ZL vs IT).

Criterion 3 is the one Q34 turns on: a rule that always returns some grouping cannot fail, and
therefore cannot verify anything. The rest of the report measures how each candidate rule fares
against these four criteria on S129's own data.

## 3. Data

Read-only copy of S129's openings: `src/codex_openings_full.csv` (from
`research/2026-12-15-formule-des-simples/resultats/openings.csv` of
alxbouchard/voynich-research). Four samples of the same 95 main faces (hand 1, class A;
45 fit + 50 check): IT-strict, ZL-strict, ZL-join, ZL-split. Each face gives the first twelve
prose slots, `?` for unreadable places.

| sample | faces | word types | tokens | faces with >=1 `?` | missing places |
|---|---:|---:|---:|---:|---|
| IT-strict | 95 | 690 | 1,139 | 1 | 1 |
| ZL-strict | 95 | 607 | 1,014 | 74 | 132 |
| ZL-join | 95 | 666 | 1,081 | 45 | 59 |
| ZL-split | 95 | 635 | 1,084 | 42 | 55 |

The ZL transcriptions mark many more unreadable places than IT; the "free repair" convention
(wild) is therefore much more permissive in ZL and results are not directly comparable across
samples in the wild version. The strict version is the fair cross-transcription comparison.

## 4. Methods (summary)

Full definitions in `PRE-REGISTRATION.md`; code in `src/q34_analysis.py`.

- **Grouping rules** (surface form only): `suf1`, `suf2` (primary), `suf3` (last 1/2/3
  characters), `stem2` (word minus last two characters), `pref2` (first two characters),
  `edit1` (connected components of the edit-distance-1 graph), `suf2-short` (suffix on words
  of at most 8 characters). 12 most frequent classes + OTHER (K = 13), as in our G2 wave.
- **Coverage**: a face is covered by two disjoint axis lists if it contains a member of each
  list; in the wild version an unreadable place can repair at most one axis and at most two
  places are used (S129's protocol). **M22** is the maximum over all 2+2 lists (post-hoc choice
  allowed, exactly as S129 allows it); M11 and M33 are the one-class and three-class analogues
  ("combined notation", "several inflections").
- **Null**: random partition of the same word inventory into 13 blocks with the same block-size
  profile, 200 draws; p = (1 + #{null >= observed})/201.
- **Held-out protocol**: best lists on the 45 fit faces, coverage measured on the 50 check
  faces; null by 199 constant-rank redistributions of words across the 95 faces.
- **Post-hoc robustness** (not pre-registered, labelled as such): frequency-stratified null
  (words permuted among blocks only within frequency strata, preserving each block's token
  mass), and a coarseness sweep K = 6...50.

## 5. Results

### 5.1 Validation

My coverage function applied to S129's published witness for IT-strict/main
(axis 1 = chol, daiin; axis 2 = chor, shol) reproduces the per-face `covered` column of
`support.csv` exactly (95/95 faces) and totals **20/95** for both wild = 0 and wild = 1,
matching S129's published maximum. With the grouping removed (every word its own class) the
value is 20 by construction of the witness. One unreadable place in IT, and the IT sample has
690 word types, matching S129's `audit.json` (words = 690, maximum = 20).

### 5.2 Coverage of class groupings at K = 13

M22 wild = 0 (strict; observed / size-matched null mean / p):

| rule | IT-strict | ZL-strict | ZL-join | ZL-split |
|---|---|---|---|---|
| suf1 | 95 / 94.0 / .39 | 93 / 93.6 / .85 | 93 / 93.9 / .92 | 93 / 93.9 / .92 |
| suf2 | 92 / 92.9 / .89 | 87 / 91.5 / 1.0 | 89 / 92.7 / 1.0 | 88 / 92.4 / 1.0 |
| suf3 | 88 / 86.7 / .43 | 87 / 85.9 / .45 | 88 / 87.2 / .52 | 86 / 86.0 / .61 |
| stem2 | **65 / 37.8 / .005** | **63 / 32.3 / .005** | **63 / 31.8 / .005** | **64 / 38.2 / .005** |
| pref2 | 94 / 92.3 / .24 | 94 / 91.3 / .16 | 94 / 91.7 / .19 | 94 / 92.1 / .20 |
| edit1 | 86 / 94.1 / 1.0 | 84 / 93.8 / 1.0 | 89 / 94.6 / 1.0 | 83 / 93.8 / 1.0 |
| suf2-short | 91 / 91.8 / .81 | 88 / 90.6 / .95 | 90 / 91.4 / .85 | 89 / 91.5 / .97 |

Wild = 1 gives the same ordering (IT: 66 for stem2, p = .005; ZL-strict 86, p = .055; ZL-join
78, p = .005; ZL-split 79, p = .015; every other rule p >= .21 in IT and >= .61 in the three ZL
samples). M33 is saturated at 72-95 (95 for most rules), M11 at 43-94. Full table:
`data/q34_summary_M22.csv`.

**Every class rule covers at least 63/95 faces, i.e. every rule passes S129's threshold of 48.**
So the escape hatch "quality in a termination / several inflections" is formally open: a reader
willing to group forms can always cover the faces. The threshold alone therefore no longer
refutes anything.

### 5.3 Specificity: only stem2 exceeds its matched null, and only in-sample

Against the block-size-matched null, only `stem2` is specific at the pre-registered level
(p <= 0.01) in all four samples (wild = 0: 65 vs 37.8, 63 vs 32.3, 63 vs 31.8, 64 vs 38.2).
`suf1`, `suf2`, `suf3`, `pref2`, `suf2-short` are indistinguishable from random groupings
(p .16-1.0), and `edit1` is *below* its null (p = 1.0): edit-distance components are less
informative than a random partition with the same block sizes.

### 5.4 The threshold loses all power at grouping granularity

The null coverage is the decisive number: at K = 13, a *random* 13-block partition already
covers 92.9 faces on average in IT (suf2's block-size profile), 95.0 in ZL-strict, and 94-95
for M33. The exact matched null stays at 87-90 at **K = 50** (IT-strict, suf2, wild = 0, 5
draws: observed 89, null 87, 88, 87, 90, 90). Only at word level (K = 690) does the maximum
fall to 20. S129's threshold of 48 can therefore discriminate only for groupings with hundreds
of classes - at which point the grouping is no longer a rule but the original word-level test.
The power argument is independent of the manuscript: any grouping coarse enough to rescue the
formula makes the test pass by construction.

### 5.5 Held-out prediction: no rule predicts the check faces

Best 2+2 lists on the 45 fit faces, coverage of the 50 check faces, wild = 1
(fit max / check / null mean / p):

| rule | IT-strict | ZL-strict | ZL-join | ZL-split |
|---|---|---|---|---|
| suf1 | 45/38/39.9/.79 | 45/44/47.7/1.0 | 45/42/45.9/.96 | 45/47/45.8/.37 |
| suf2 | 45/39/38.5/.64 | 45/40/46.1/1.0 | 44/43/44.0/.66 | 45/43/43.9/.69 |
| suf3 | 42/32/36.2/.90 | 45/45/46.1/.79 | 44/42/44.5/.90 | 43/44/43.9/.59 |
| stem2 | 33/32/33.2/.72 | 43/43/46.0/.97 | 39/39/42.9/.98 | 39/39/42.7/.94 |
| pref2 | 44/41/40.7/.54 | 45/46/46.7/.70 | 45/45/46.0/.79 | 45/45/45.6/.73 |
| edit1 | 42/48/49.9/1.0 | 45/49/50.0/1.0 | 44/49/50.0/1.0 | 41/49/50.0/1.0 |
| suf2-short | 45/39/40.0/.74 | 45/40/46.1/1.0 | 44/43/44.7/.79 | 45/45/44.3/.54 |

No rule has a predictive positive: the smallest p is 0.37 (ZL-split suf1) and the stem2 rule,
the only in-sample specific one, has p = 0.71-0.98. The fit maxima are saturated (33-45 of 45)
and the check values are at the redistribution null.

### 5.6 Post-hoc: the stem2 specificity is explained by token mass

A frequency-stratified null keeps each block's token-frequency composition and permutes words
among blocks within frequency strata. Under it, stem2 falls to p = 0.085 (IT) and p = 0.68
(ZL-strict); suf2 p = 0.98, suf3 p = 0.70-0.98, edit1 p = 0.41-0.91. The apparent stem2 signal
in section 5.3 is therefore carried by the unequal token mass of the stem blocks, not by
morphological structure beyond frequency.

### 5.7 Witness stability across transcriptions

The optimal stem2 lists are identical in all four samples: axis 1 = {OTHER, ch}, axis 2 =
{sh, s}. For suf2: {OTHER, dy} vs {in, ky} in three samples ({OTHER, in} vs {or, s} in
ZL-split). The witnesses are stable, but they are simply the most frequent classes (OTHER plus
the most common stems/suffixes): stability of frequent classes is not evidence of a paradigm.

## 6. Decision outcomes (pre-registered rules)

- **H-escape empty** (every rule M22 < 48): **rejected** - every rule covers >= 63.
- **H-non-specific** (reaches 48 but p > 0.01 or check p > 0.01): **confirmed for every rule** -
  all rules except stem2 have size-matched p > 0.01; stem2 fails held-out prediction
  (p >= 0.71) and the frequency-stratified null (p >= 0.085).
- **H-specific** (p <= 0.01 and check p <= 0.01): **not confirmed for any rule**.

## 7. What we established instead, what is missing, and why text alone cannot progress

**Established.** (i) S129's escape hatches, operationalized as class groupings, are formally
open but evidentially empty: any grouping of K = 13-50 classes covers most faces, exactly like a
random grouping of the same granularity. (ii) The only in-sample specific rule (shared-prefix
stems) is explained by token frequency and does not predict held-out faces. (iii) The
held-out protocol of S129 gives no predictive positive for any grouping rule. (iv) M11 and
M33 ("combined notation", "several inflections") are even more saturated.

**Missing.** An external anchor that fixes the grouping before interpretation: a known-language
lexicon or paradigm inventory, a datable aligned gloss, a parallel text, or an accepted
decipherment whose grouped forms are then checked on passages not used to build it. S129's own
protocol says it explicitly: a predictive positive would demonstrate a recurring construction,
but *"une équivalence de sens requiert une preuve extérieure"*.

**Why no further progress from text alone.** A text-internal rule can only use distributional
regularities, and these are matched by non-morphological sources: a homophone repertoire
produces perfectly interchangeable "variants" (our Q57 wave measured context interchangeability
of near-variant pairs at 0.050 in ZL and 0.055 in IT, at the level of a calibrated
multi-spelling control, well above Latin/Italian 0.006-0.013); a template generator reproduces
suffix-class grammar (our G2 wave: the suffix transition matrix is indistinguishable from Latin
and Italian prose, while the battery is saturated and non-specific); and any
partition can be chosen post hoc. Conversely, a grouping fine enough to retain the test's power
(K near the word count) is the word-level test that S129 already refuted. There is no
intermediate granularity where the grouping both passes and is falsifiable, and no
text-internal statistic can separate "inflection" from "homophony" or "template" because all
three produce contextually interchangeable forms.

## 8. Relation to our other waves

- `wave7/g2-suffix-grammar`: suffix transition matrices are natural-like but the measures are
  saturated and non-specific - the same pattern as here at the grouping level.
- `wave10/q57-multi-spelling`: context interchangeability of edit-1 variants is real but at the
  level of a homophone control; a multi-spelling repertoire stays possible.
- `wave5/b8-neighbors`: the suffix-class bigram beats the word bigram (class capture 2.66 ZL,
  3.25 IT): the text is suffix-driven, which is compatible with morphology *or* with a
  constrained notation.
- `wave2/b6-line-grammar`, `wave6/b10-meter`: line-final morphology is a strong positional
  slot; positional grammar is not inflectional evidence.

## 9. Limitations

- K = 13 saturates the coverage; the exact matched null was computed up to K = 50 only, and the
  approximate large-K curve in `data/q34_Kcurve.json` uses equal-size blocks (a different
  convention) and is not used for any decision.
- 200 null draws bound p at 0.005; post-hoc analyses have fewer draws (labelled).
- The wild convention is much more permissive in ZL (74/95 faces with unreadable places) than
  in IT (1/95); strict results are the cross-transcription comparison.
- Class definitions are coarse (character suffixes, exact stems); a linguistically motivated
  segmentation is not available and cannot be, since no word has a verified meaning.
- S129's 95 faces are a hand-1 class-A selection; the threshold 48 is theirs and was not
  retuned.
- Nothing here says the Voynich text is or is not a language: it says that the grouping
  requirement cannot be verified from the text alone.

## 10. Conclusion

Q34 cannot be closed by exhibiting an independently verifiable grouping rule: no text-internal
rule of the tested families is specific, predictive and stable at once, and the S129 escape
hatches are only "open" at a granularity where the test has no power. It is closed as a
negative methodological result: any reading that supposes inflections must bring an external
anchor that fixes its grouping, otherwise the grouping is not distinguishable from an arbitrary
post-hoc partition. Files: `PRE-REGISTRATION.md`, `src/q34_analysis.py`,
`src/q34_sweep.py`, `src/q34_strat_null.py`, `src/q34_Kcurve_approx.py`, data in `data/`
(`q34_results.json`, `q34_summary_M22.csv`, `q34_predictive.csv`, `q34_sweep.json`,
`q34_strat_null.json`, `q34_K50_exact.json`, `q34_Kcurve.json`), S129 sources in `src/codex_*`.
