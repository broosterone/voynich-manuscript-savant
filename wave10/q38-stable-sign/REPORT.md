# Q38 - Stable sign value: does a repeated sign keep one value across words?

**Workstream Q38, wave 10 - 2026-12-16.**
No decipherment is attempted; every token is an unread form. This report
executes the open question left after study 125 of `alxbouchard/voynich-research`.

## Résumé (français)

La question Q38 (après l'étude 125) demande quel signe se répète et s'il garde
une même valeur sur des mots différents, avec des contrôles prévus en hébreu et
pour les homophones. Nous la reformulons en un test de prédiction : l'identité du
signe répété dans un mot est-elle prévisible à partir du reste du mot, par
validation croisée ? Sur des contrôles hébreux (Torah et Kuzari, 34 000 mots
chacun), la compétence est positive pour l'hébreu simple (+0,130 et +0,125),
réduite mais positive avec des homophones (+0,026 à +0,072), nulle après une
permutation renouvelée à chaque mot (-0,004 à +0,003) et négative pour des textes
de Markov ou aléatoires. Sur le manuscrit, la compétence atteint +0,396 (ZL),
+0,401 (IT) et +0,267 (GC), au-dessus de leurs propres modèles de n-grammes
(+0,094 à +0,177 d'excédent). En unités EVA, elle vaut encore +0,126 et +0,108,
soit la plage de l'hébreu simple. Un générateur à gabarits positionnels échoue
partout (compétence négative), ce qui exclut une simple structure de forme des
mots. Le signe répété conserve donc une identité cohérente d'un mot à l'autre,
sans que ce test établisse une valeur de lecture, une clé ou un sens.

## 1. Question and source

Q38 of the open-questions register (docs/PISTES.md, section "Après l'étude 125"):

> Quel signe se répète et conserve-t-il une même valeur sur des mots différents ?
> Un essai doit prévoir des contrôles en hébreu et des homophones.

The source report is research/2026-12-15-profils-de-repetition/RAPPORT.md. It
reproduces the 2016 Hauer-Kondrak language-identification result (Hebrew first
for the Voynich, distance 0.020214) and ends on this remark:

> Le profil 2, 1, 1, 1 de FCC89 oublie précisément quel signe revient deux fois.
> Une substitution fixe qui conserve les signes oblige les deux C à donner deux
> exemplaires de la même lettre. C'est une contrainte supplémentaire que la
> statistique publiée ne mesure pas.

The published profile statistic keeps only the sorted multiplicities of each
word. Under a fixed substitution the two equal signs of FCC89 must decrypt to
two copies of one letter; the profile does not check *which* sign repeats. Q38
asks for the missing test, with predictions for Hebrew and for homophones.

## 2. Precise restatement (documented interpretation)

The one-line question does not define an observable, so it was restated before
any computation on the manuscript as:

**P1.** In words where exactly one distinct sign repeats, is the identity of
that sign predictable from the rest of the word? If every sign keeps one value
across words (a function sign -> letter, possibly many signs per letter), the
repeated sign should be predictable, because a doubled letter is constrained by
the other letters of the word (roots, patterns, phonotactics). If a sign changes
value with context (polyphony) or with every occurrence (fresh permutation), it
should not be.

**P2.** Is the repetition dominated by adjacent identical pairs, and how
concentrated on a few signs is it?

This is the reading that follows the source's words ("which sign repeats and
does it keep the same value on different words"). It does not test meaning.

## 3. Data

Voynich, shared read-only files in `tmp/voynich-2026-12-16/`:

| file | edition | sha256 |
|---|---|---|
| ZL3b-n.txt | Zandbergen-Landini EVA- | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | Takahashi EVA-T | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| GC2a-n.txt | v101 | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |

Primary reading: P0 (ordinary prose) loci, 33 885 (ZL), 33 383 (IT) and
35 540 (GC) tokens. Tokens containing `?` are dropped; `@NNN` references become
one private-use sign; EVA characters are the signs, the same convention as the
five-sign FCC89 example. After this cleaning ZL has 95 distinct signs of which
21 cover 99.91 % of tokens (IT: 21 distinct, 20 covering 100 %; GC: 132 signs, 44 covering 99.8 %).

Hebrew references, downloaded open sources kept in `data/`:

- Westminster Leningrad Codex (openscriptures/morphhb), Torah: Gen, Exod, Lev, Num, Deut;
- Kuzari (Sefaria API), five parts.

Hebrew words keep letters only, the five final forms are merged with their
ordinary letters (22 letters), and each source is subsampled to 33,976 words
(seed 1) before building controls.

## 4. Method

`PRE-REGISTRATION.md` was written after instrument calibration on Hebrew and
synthetic controls only, and before any computation on the Voynich; its sha256
is `e30cc91e008f0c98e826ac69e954df6cdc3b7c56b20b5229e3a9015a0cb9d9ce`
(`data/prereg.sha256`). No definition or threshold changed afterwards.

**P1 predictor.** Cases are word tokens whose multiset has exactly one distinct
sign repeated (count >= 2). The rest is the sorted tuple of all other signs
(two occurrences of the target removed). A leave-one-out naive Bayes over
word-internal co-occurrence scores each candidate sign `c` by
`sum_t log((cooc(c,t)+0.5)/(n(c)+0.5*K))` over the rest signs `t`.
Accuracy is the share of cases where the top score is the true sign; the
baseline always predicts the most frequent repeated sign.
**Skill = accuracy - baseline** (normalised skill is also tabulated).

**P2** doublet share: adjacent identical pairs / all repeat events (occurrences
beyond the first of a sign in a word). **P3** top-5 share of repeat events.
**P4** the 2,1,1,1-profile census: which sign repeats in such words.

**Controls**, identical for Hebrew and (where applicable) Voynich:
homophones k = 2, 3 (each letter written with k signs, i.i.d. per occurrence);
positional homophones (word-initial sign vs other); polyphony (letters merged in
pairs into 11 signs); per-word alphabet permutation; i.i.d. random text with the
same word lengths; sign Markov models of order 2 and 3 fitted on the same words;
and a position-template generator (per length and position independent unigram
distributions), added after the primary results to probe word-shape structure.

## 5. Hebrew controls (34k words each)

Skill ranges over seeds:

| control | Torah | Kuzari |
|---|---:|---:|
| plain | **+0.130** | **+0.125** |
| homophones k=2 | +0.044 .. +0.069 | +0.060 .. +0.072 |
| homophones k=3 | +0.034 .. +0.038 | +0.026 .. +0.047 |
| positional homophones | +0.174 | +0.282 |
| polyphony pairs | +0.067 / -0.003 | +0.032 / -0.043 |
| per-word permutation | -0.004 .. +0.003 | -0.004 .. +0.002 |
| random text | -0.094 .. -0.111 | -0.148 .. -0.160 |
| Markov 2 | -0.015 .. -0.006 | -0.059 .. -0.045 |
| Markov 3 | -0.033 .. -0.003 | -0.047 .. -0.043 |
| position-template | -0.013 | -0.112 |

Predictions 1-3 of the pre-registration hold on both sources: plain Hebrew is
positive, homophones stay positive but lower, positional homophones stay
positive. Per-occurrence randomization gives exactly zero and n-gram or random
generators are non-positive. Polyphony is weak and unstable, as predicted.
Doublet share is 0.13 for language-like text (0.29-0.35 under polyphony,
0.44-0.50 for random text); top-5 share is 0.80 for plain Hebrew and 0.24 under
per-word permutation. The test is therefore valid, with the documented limits
below.

## 6. Results on the manuscript

P0 prose, EVA characters (permutation band and Markov maxima from 5 and 4
generated controls respectively):

| reading | tokens | cases | acc | base | skill | perm band | Markov2 max | Markov3 max | excess over best n-gram |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| ZL-P0 | 33 885 | 10 970 | 0.742 | 0.346 | **+0.396** | -0.003 .. +0.002 | +0.260 | +0.260 | **+0.136** |
| IT-P0 | 33 383 | 11 064 | 0.742 | 0.342 | **+0.401** | +0.002 .. +0.007 | +0.224 | +0.196 | **+0.177** |
| GC-P0 | 35 540 | 5 201 | 0.645 | 0.378 | **+0.267** | -0.006 .. -0.003 | +0.173 | +0.141 | **+0.094** |

Pre-registered gates:

- **G1: IDENTITY-POSITIVE.** ZL +0.396 >= +0.05, IT and GC also >= +0.05, none <= 0.
- **G2: above controls** for all three readings (excess >= +0.03).
- Interpretation band (>= +0.10): *language-like identity consistency* for all three.

The 2,1,1,1 census (P4) shows the same in his own example's terms. In ZL,
3 120 words have that profile and the repeated sign is `i` in 1 261 of them
(40 %), `e` in 919 (29 %), `o` in 513 (16 %); the top five carry 94 %. The
Torah gives 1 870 such words with ו 456, מ 373, ה 351, י 214, ב 117 (top five
81 %); the Kuzari gives ה 592, ו 540, מ 364, נ 279, י 235 (79 %). A per-word
permutation drops the top-five share to 0.26 (Torah) and 0.15-0.16 (ZL). So
"which sign repeats" is highly structured in the manuscript, not uniform.

## 7. Robustness

**Depot units** (`cth ckh cph cfh ch sh iii ii eee ee` grouped greedily, the
convention that treats `ee` as one sign):

| reading | acc | base | skill | Markov2 max | Markov3 max | excess |
|---|---:|---:|---:|---:|---:|---:|
| ZL-units | 0.623 | 0.497 | **+0.126** | +0.068 | +0.074 | +0.052 |
| IT-units | 0.616 | 0.508 | **+0.108** | +0.059 | +0.023 | +0.049 |

This is the most important robustness check: the character-level skill (+0.40)
is partly an EVA artefact of writing multi-stroke signs as digraphs (`ch`,
`sh`, `cth`, `ee`, `ii`). With composed units, the skill falls to +0.11..+0.13,
which is exactly the plain-Hebrew range (+0.125..+0.130), and it remains above
the unit-level Markov controls.

**Other variants.** All loci (not only P0): ZL +0.398, IT +0.402, GC +0.250.
Currier strata on ZL P0: A +0.417 (3 600 cases), B +0.355 (7 370 cases) - both
positive, so the signal is not one section's habit. Hebrew with final forms kept
(Genesis only): +0.072, lower than the merged-letter Torah value but still
positive.

**Doublet share.** ZL 0.53, IT 0.52, GC 0.24 in characters - as high as random
text, but the Markov controls of the manuscript itself give 0.43-0.47 (ZL, IT)
and 0.24-0.28 (GC), so this is the manuscript's skewed sign frequencies. In units it collapses to 0.02
(ZL, IT), below Hebrew's 0.13: the apparent doublets are mostly the EVA
digraph convention, not doubled letters.

## 8. What is established, and what is not

Established, within this test:

1. The identity of the repeated sign in the Voynich is strongly predictable
   from the rest of its word (+0.27 to +0.40 in EVA characters), far above a
   per-word randomization (0.00) and above its own sign bigram and trigram
   models by +0.09 to +0.18.
2. In the composed-unit reading the skill is +0.11..+0.13, the same range as
   unpointed Hebrew prose (+0.125..+0.130), and still above the unit-level
   n-gram controls.
3. A position-template generator - which keeps every word's length and each
   position's sign preferences but no dependence between positions - produces
   *negative* skill on the Voynich (-0.04 to -0.14) as on Hebrew. Word-shape
   templates alone therefore do not explain the result.
4. This matches every stable-value regime tested on Hebrew, including
   homophonic ones; it rules out a sign whose value is redrawn per occurrence,
   and a purely low-order n-gram process.

Not established:

- **Not a proof of stable values.** The test is necessary, not sufficient. A
  structured generator with consistent sign identities could pass; the test
  says nothing about meaning, key or language.
- **Homophones are not excluded**; they lower the skill but stay positive. The
  test cannot separate plain from homophonic substitution.
- **Polyphony is only weakly detected** (Hebrew polyphony controls range from
  -0.04 to +0.07), so a polyphonic system with strong context regularities
  could still score positive.
- **Higher-order controls** (n-grams of order 4-5) were not run; some of the
  excess over trigrams may be longer local dependencies rather than values.
- Sign segmentation is uncertain (EVA vs units), and the Hebrew references are
  unpointed consonantal text of two genres only.

## 9. Next test

1. Repeat with order-4 and order-5 Markov controls and a syllable/template
   generator fitted to the manuscript; if the excess survives, it is stronger.
2. Run the same predictor on known homophonic ciphers (e.g. Copiale or the
   Zodiac ciphers) to get an empirical ceiling for homophonic text.
3. Use the identity signal as a fingerprint: compare the per-sign repeat profiles
   of the Voynich with Hebrew and with its homophonic variants under a common
   alphabet size, instead of only aggregate skill.
4. Extend the census (P4) to every profile class and to GC's own unit
   decomposition, which is the only transcription with a published unit system.

## 10. Files

- `PRE-REGISTRATION.md` - frozen design, hash in `data/prereg.sha256`
- `src/ivtff.py`, `src/corpora.py`, `src/q38.py`, `src/run_battery.py`
- `data/results_hebrew.json`, `data/results_voynich.json`,
  `data/results_variants.json`, `data/results_currier.json`,
  `data/results_all.csv`
- Hebrew sources: `data/*.xml` (morphhb, CC BY 4.0), `data/kuzari*.json`
  (Sefaria API)

Reproduce from `src/`: `python3 run_battery.py hebrew` then
`python3 run_battery.py voynich` then `python3 run_battery.py variants`.
