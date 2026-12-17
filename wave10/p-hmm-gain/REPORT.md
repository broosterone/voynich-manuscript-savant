# P HMM gain - REPORT

Workstream P (held-out HMM gain), wave 10, Voynich assault, 2026-12-16.
Folder: `wave10/p-hmm-gain/`. Pre-registration: `PRE-REGISTRATION.md` (written before any
statistic of this workstream was computed). All code in `src/`, raw outputs in `data/`.

**Headline:** the HMM gain is *not* language-like at the validated glyph level - the
Voynich (+1.65 bits/letter) matches the Naibbe ciphertext (+1.70) and is ~0.9 bits above
Latin, Italian and the Timm-style generator. At the word level the result is ambiguous
(closest to Italian on dU, closest to Naibbe on the joint profile) and the estimator
fails its known-answer controls, so those numbers stay descriptive.

## Résumé (français)

Question : le gain de vraisemblance hors échantillon d'un HMM (chaîne de Markov cachée)
sur le texte de Voynich ressemble-t-il à celui d'une langue naturelle ? Nous ajustons des
HMM discrets (niveau mot et niveau glyphe) sur une partie du texte et mesurons le gain de
log-vraisemblance sur les parties tenues à l'écart, au-delà des modèles unigramme et
Markov d'ordre 1. Quatre contrôles connus (latin, italien, chiffrement de Naibbe, texte
généré façon Timm) sont ramenés à la même taille, avec des contrôles par permutation et
des corpus synthétiques à réponse connue. Au niveau mot, l'estimateur échoue à ses
contrôles à réponse connue : les valeurs restent descriptives ; le gain du Voynich tombe
dans la plage des langues, mais son profil est plus proche du chiffrement et 39 % du gain
de ZL survit à une permutation des mots dans chaque ligne. Au niveau glyphe, l'estimateur
est validé : le gain du Voynich est presque identique à celui du chiffrement verbose de
Naibbe et très supérieur au latin, à l'italien et au générateur. Conclusion : le gain de
HMM ne fournit aucun indice en faveur d'une langue naturelle ; la structure séquentielle
de surface ressemble à celle d'un chiffrement.

## 1. Question and source

Does the Voynich text show an out-of-sample HMM gain that is *language-like*? The
question comes from PR #7 of the parallel Codex-built project
(`alxbouchard/voynich-research`, contributor marceloadryao, branch
`contrib/distributional-grammar-audit`): its "distributional grammar audit" reports a
word-level HMM sequential gain over a unigram baseline of +0.0453 bits/token for Voynich B
(ZL3b), +0.0595 (IT2a), +0.0571 (Hand 2), +0.0714 for single-author Macer Latin, +0.0186
for a Naibbe-style verbose slot cipher and +0.0059 for `fabriquer4.py`, with Currier A /
Hand 1 negative. Our wave-9 backlog sweep (`wave9/q2-issues/REPORT.md`) listed the
"held-out HMM gain" as a named coverage gap: our dependence measures are plug-in mutual
information, not held-out HMM likelihood. This workstream re-tests the question
independently, with fixed thresholds, known-answer controls and matched-size corpora.

## 2. Data

Read-only inputs (md5 in section 10):

| corpus | source | status |
|---|---|---|
| ZL | `tmp/voynich-2026-12-16/ZL3b-n.txt` via `wave1/b1-corpus/data/tokens_zl.jsonl` | Voynich, EVA- |
| IT | `tmp/voynich-2026-12-16/IT2a-n.txt` via `wave1/b1-corpus/data/tokens_it.jsonl` | Voynich, EVA-T |
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218) | natural language |
| ITALIAN | `wave3/c4-battery/data/pg45334_raw.txt` (Manzoni, #45334) | natural language |
| NAIBBE | `wave2/e1-bounds/data/naibbe_ciphertext.txt` | verbose homophonic cipher of LATIN |
| TIMM | `wave2/e1-bounds/data/timm_selfcitation.txt` | self-citation generator caricature |

Voynich lines are the paragraph lines (`meta` matching `^[@+=&*]P`). Tokens are
normalised (NFD, combining marks dropped, lowercase, `^[a-z]+$` only). Each corpus is
sampled to a matched size by shuffling its lines (seed 20261216) and taking whole lines
until 20,000 word tokens are reached. NAIBBE and LATIN share the same underlying text and
are not independent; ITALIAN is 19th-century prose; TIMM is our documented caricature
(`wave2/e1-bounds/src/timm_schinner.py`), not the authors' code.

## 3. Method

Full definitions are in `PRE-REGISTRATION.md`. In brief:

- **Sequences.** Word level: each line is a sequence of word tokens. Glyph level: each
  word is a separate sequence of its letters (word lengths stay external to every model).
  No end-of-line symbol, so no model can gain by modelling line lengths.
- **Splits.** 5-fold cross-validation over lines (seed 20261216); inside each training
  fold, 20% of the lines are the inner validation set used for all hyperparameters.
- **Models.** Unigram (add-0.5); interpolated first-order Markov (lambda on validation);
  discrete HMM with K hidden states, Baum-Welch EM (batched scaled forward-backward in
  numpy), 2 restarts, K in {2,3,4,6,8,10,12,16} selected on validation. Vocabulary from
  the training fold (count >= 2, else UNK).
- **Metrics.** `dU = bits(unigram) - bits(HMM)` (the PR #7 statistic), `dB = bits(bigram) -
  bits(HMM)`, `G1 = bits(unigram) - bits(bigram)`. Bits are per word (word level) or per
  letter (glyph level); 99% bootstrap CIs over held-out lines.
- **Controls.** Four known-status corpora; two shuffles (words within lines; letters
  within words); five known-answer synthetics with ZL line lengths.

## 4. Results

### 4.1 Known-answer controls (D0)

Word level (the pre-registered primary): the HMM estimator does **not** pass its known-answer
controls. On an i.i.d. word sample of the same size it is 0.033 bits *worse* than the
unigram; on a first-order Markov sample it is 0.090 bits worse than the bigram; and on a
true 3-state HMM sample it gains only +0.023 bits over the unigram, below the registered
0.05 threshold.

| synthetic | expected | measured | registered | outcome |
|---|---|---|---|---|
| SYN_iid (word) | dU ~ 0 | dU = -0.0328 [-0.0387, -0.0263] | abs(dU) <= 0.01 | FAIL |
| SYN_bigram (word) | dB ~ 0 | dB = -0.0901 [-0.0985, -0.0807] | abs(dB) <= 0.01 | FAIL |
| SYN_hmm (word, 3 states) | dU > 0.05 | dU = +0.0232 [+0.0096, +0.0347] | dU >= 0.05 | FAIL |
| SYN_letters_iid (glyph) | dU ~ 0 | dU = -0.0001 [-0.0003, 0.0000] | abs(dU) <= 0.01 | PASS |
| SYN_letters_hmm (glyph, 3 states) | dU > 0.05 | dU = +0.4593 [+0.4514, +0.4674] | dU >= 0.05 | PASS |

All three word-level failures are in the *conservative* direction (the HMM is worse than
the baseline), so the word-level gain is not manufactured by the estimator, but its scale
is not calibrated. The glyph-level estimator passes both controls. Per the pre-registered
rule, the word-level D1/D2/D4 outcomes below are therefore **descriptive only**, while the
glyph-level ones are decided.

### 4.2 Word level (descriptive; D0 failed)

Bits per word token, pooled over 5 folds; positive dU/dB = HMM better.

| corpus | tokens | unigram | bigram | HMM | G1 | dU (99% CI) | dB (99% CI) | K per fold |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 20009 | 7.448 | 7.416 | 7.340 | +0.0315 | +0.1077 [+0.0911, +0.1236] | +0.0763 [+0.0597, +0.0928] | [10, 12, 10, 16, 4] |
| IT | 20000 | 7.430 | 7.407 | 7.335 | +0.0229 | +0.0945 [+0.0786, +0.1099] | +0.0717 [+0.0566, +0.0877] | [8, 10, 10, 16, 6] |
| LATIN | 20007 | 7.497 | 7.116 | 7.495 | +0.3809 | +0.0026 [-0.0096, +0.0146] | -0.3783 [-0.4061, -0.3497] | [8, 8, 3, 16, 8] |
| ITALIAN | 20009 | 7.082 | 6.681 | 6.922 | +0.4014 | +0.1598 [+0.1454, +0.1744] | -0.2417 [-0.2667, -0.2189] | [3, 8, 10, 8, 16] |
| NAIBBE | 20007 | 7.690 | 7.687 | 7.699 | +0.0033 | -0.0092 [-0.0201, +0.0026] | -0.0125 [-0.0240, -0.0005] | [8, 4, 8, 8, 10] |
| TIMM | 20006 | 6.940 | 6.849 | 7.064 | +0.0911 | -0.1247 [-0.1384, -0.1115] | -0.2159 [-0.2374, -0.1960] | [12, 16, 12, 8, 10] |

The Voynich dU (+0.108 ZL, +0.095 IT) lies between the two natural languages (+0.003
Latin, +0.160 Italian), and well above the cipher (-0.009 Naibbe) and the generator
(-0.125 Timm). Independent bootstrap differences of ZL against each control (95%):

| control | ZL - control | 95% CI |
|---|---:|---|
| LATIN | +0.105 | [+0.090, +0.121] |
| ITALIAN | -0.052 | [-0.068, -0.035] |
| NAIBBE | +0.117 | [+0.102, +0.133] |
| TIMM | +0.233 | [+0.217, +0.249] |

**The profile matters more than dU alone.** In the joint (G1, dU) plane the Voynich is
closest to NAIBBE (Euclidean 0.12) and not to a language (LATIN 0.37, ITALIAN 0.37): its
first-order gain is tiny (+0.031, like Naibbe's +0.003) while its HMM gain over the bigram
is positive (+0.076) - in every control the HMM fails to beat the bigram (dB from -0.38
to -0.01). The Voynich is the only corpus whose hidden-state model beats a first-order
Markov model. On dU alone the pre-registered D2 rule returns
"language-like" (closest control ITALIAN, margin 0.052 + 0.005 < 0.117 to the nearest
non-language control); on the joint profile it would return "cipher-like".

**Currier A/B (descriptive).** Splitting the ZL sample by the Currier language of its
pages: A (n = 6,389 held-out words) dU = -0.0276 [-0.0491, -0.0068], K = [6, 12, 16, 10, 12];
B (n = 13,264) dU = +0.0772 [+0.0596, +0.0959], K = [8, 16, 12, 16, 10]. This reproduces the
sign split reported by PR #7 (A negative, B positive) on a different pipeline, but the two
halves differ in size (the ZL sample is B-heavy), so size is a confound here.

**Vocabulary cap 250 (descriptive, reference-style).** With only the 250 most frequent
training types (+UNK), every corpus gains: ZL +0.145, IT +0.140, LATIN +0.101, ITALIAN
+0.245, NAIBBE +0.042, TIMM +0.019. The ordering ZL between LATIN and ITALIAN is
preserved; the gap to NAIBBE and TIMM shrinks.

**K selection is weakly identified.** The median validation gap between the selected K and
the second-best K is 0.004-0.015 bits for the six corpora, i.e. the K choice is essentially
noise; the per-line bootstrap does not include this variance.

### 4.3 Glyph level (validated by D0)

Bits per letter token (letters only; each word is a separate sequence, so word lengths
are external).

| corpus | tokens | unigram | bigram | HMM | G1 | dU (99% CI) | dB (99% CI) | K per fold |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL | 99733 | 3.866 | 2.471 | 2.218 | +1.3944 | +1.6473 [+1.6319, +1.6618] | +0.2529 [+0.2459, +0.2605] | [16, 16, 16, 16, 16] |
| IT | 101416 | 3.863 | 2.478 | 2.237 | +1.3851 | +1.6265 [+1.6117, +1.6407] | +0.2414 [+0.2351, +0.2482] | [16, 16, 16, 16, 16] |
| LATIN | 120102 | 3.989 | 3.361 | 3.275 | +0.6286 | +0.7145 [+0.7066, +0.7221] | +0.0859 [+0.0788, +0.0924] | [16, 16, 16, 16, 16] |
| ITALIAN | 91883 | 4.008 | 3.327 | 3.288 | +0.6808 | +0.7203 [+0.7121, +0.7286] | +0.0395 [+0.0329, +0.0453] | [16, 16, 16, 16, 16] |
| NAIBBE | 105674 | 3.868 | 2.408 | 2.169 | +1.4599 | +1.6993 [+1.6876, +1.7102] | +0.2393 [+0.2334, +0.2449] | [16, 16, 16, 16, 16] |
| TIMM | 112276 | 3.966 | 3.453 | 3.224 | +0.5121 | +0.7417 [+0.7253, +0.7586] | +0.2296 [+0.2218, +0.2376] | [16, 16, 16, 16, 16] |

The Voynich (+1.647 ZL, +1.627 IT) sits 0.052 bits from the verbose cipher NAIBBE
(+1.699) and about 0.90 bits above both natural languages (LATIN +0.715, ITALIAN +0.720)
and the generator (TIMM +0.742). The gap to NAIBBE is an order of magnitude smaller than
the gap to any other control. Bootstrap differences (95%): ZL - NAIBBE = -0.052
[-0.067, -0.038]; ZL - ITALIAN = +0.927 [+0.913, +0.940]; ZL - LATIN = +0.933
[+0.919, +0.945]; ZL - TIMM = +0.905 [+0.887, +0.922]. On the pre-registered D2 rule this
is **cipher-like**. K = 16 was selected in every fold for every corpus, so the K grid is
at its boundary and the absolute gains are lower bounds.

Equal-letter sensitivity (90,000 letters instead of 20,000 words): ZL +1.652, IT +1.627,
NAIBBE +1.697, LATIN +0.724, ITALIAN +0.714, TIMM +0.750 - the same ordering, differences
<= 0.01 bits.

### 4.4 Shuffle controls

**Glyph level, S_word** (words shuffled within lines): exactly the same dU as the real run
for all six corpora (difference 0.0000). This is expected by construction - words are
independent sequences at the glyph level - and serves as a determinism check.

**Glyph level, S_glyph** (letters shuffled within words): 83-96% of the HMM gain
disappears, but a residual remains, carried by word lengths and letter marginals.

| corpus | real dU | dU after letter shuffle | residual share |
|---|---:|---:|---:|
| ZL | +1.647 | +0.283 | 17% |
| IT | +1.627 | +0.292 | 18% |
| LATIN | +0.715 | +0.031 | 4% |
| ITALIAN | +0.720 | +0.094 | 13% |
| NAIBBE | +1.699 | +0.259 | 15% |
| TIMM | +0.742 | +0.067 | 9% |

**Word level, S_word**:

| corpus | real dU | dU after word shuffle | residual share |
|---|---:|---:|---:|
| ZL | +0.108 | +0.042 | 39% |
| IT | +0.095 | +0.007 | 7% |
| LATIN | +0.003 | -0.095 | - |
| ITALIAN | +0.160 | -0.047 | - |
| NAIBBE | -0.009 | -0.096 | - |
| TIMM | -0.125 | -0.130 | - |

The ZL residual (+0.042 bits) is the largest of all word-level corpora: within a line,
the *multiset* of words already gives the HMM more than a unigram does. Shuffling only
changes the order, so this residual is line-level lexical heterogeneity (each line has a
characteristic vocabulary mix), not sequential grammar. IT does not share it (7%).

Literal D3 outcome: **fails at both levels** (word ZL: 0.042 > 0.01 and 39% > 25%; glyph
ZL: 0.283 > 0.01, although the share is 17% < 25%).

## 5. Pre-registered decisions

| rule | level | outcome |
|---|---|---|
| D0 estimator validity | word | **FAIL** (iid -0.033, bigram dB -0.090, true HMM +0.023) |
| D0 estimator validity | glyph | **PASS** (iid -0.0001, true letter HMM +0.459) |
| D1 Voynich gain real | word | pass (descriptive\*): ZL +0.108, IT +0.095, 99% CI > 0 |
| D1 Voynich gain real | glyph | **pass**: ZL +1.647, IT +1.627, 99% CI > 0 |
| D2 language-like | word | language-like (descriptive\*) - closest ITALIAN, both transcriptions |
| D2 language-like | glyph | **cipher-like** - closest NAIBBE (0.052), both transcriptions |
| D3 shuffle gate | word | **FAIL** (39% residual for ZL) |
| D3 shuffle gate | glyph | **FAIL** literally (0.283 > 0.01; ratio 17%) |
| D4 beyond first order | word | pass (descriptive\*): dB +0.076, 99% CI > 0 |
| D4 beyond first order | glyph | **pass**: dB +0.253, 99% CI > 0 |

\* The word-level D1/D2/D4 are descriptive only: the pre-registered D0 rule forbids claims
when the word-level known-answer controls fail. The glyph-level rules are decided because
its D0 passed (the pre-registration applies D0 per level, with glyph analogues).

## 6. Interpretation

**Is the HMM gain language-like?**

- At the validated glyph level: **no**. The Voynich dU (+1.647 ZL, +1.627 IT) is 0.05-0.07
  bits from the verbose cipher NAIBBE (+1.699) and ~0.9 bits from both natural languages
  (LATIN +0.715, ITALIAN +0.720) and the generator (TIMM +0.742). The equal-letter
  sensitivity gives the same ordering. The pre-registered D2 rule returns cipher-like for
  both transcriptions.
- At the word level (unvalidated): the raw dU is inside the natural-language range and the
  D2 rule returns language-like (closest ITALIAN), but the joint (G1, dU, dB) profile is
  closest to NAIBBE, the shuffle control keeps 39% of the ZL gain (bag-of-words-per-line),
  and the estimator fails all three of its known-answer controls. The honest reading is
  "ambiguous, with cipher-like profile".
- Overall: the HMM gain does not provide evidence that the Voynich text is a natural
  language. The one validated statement is that its within-word sequential regularity
  resembles the EVA surface of a verbose homophonic cipher. Note that this does not decide
  language vs cipher - NAIBBE is itself a cipher of Latin - it only says the surface is
  cipher-shaped.
- The Voynich-specific anomaly is the word-level line heterogeneity (39% residual), which
  points to line-level register/topic structure rather than to sequential grammar.
- Currier B (+0.077) carries a positive word-level gain while Currier A (-0.028) is
  negative, reproducing the PR #7 split. The Currier split was run only at the word level.

## 7. Relation to PR #7

The reference (PR #7) used a word-level HMM with 10 states, a vocabulary capped at the 250
most frequent types, paragraph sequences, an alternating even/odd folio split, and a
unigram baseline. Their numbers: Voynich B +0.0453 (ZL3b), +0.0595 (IT2a), +0.0571 (Hand 2),
Macer Latin +0.0714, Naibbe-style slots +0.0186, fabriquer4 +0.0059, Voynich A / Hand 1
-0.0399 / -0.0487.

My matched-size runs:

| corpus | full vocabulary | vocabulary cap 250 |
|---|---:|---:|
| ZL | +0.108 | +0.145 |
| IT | +0.095 | +0.140 |
| LATIN (Caesar) | +0.003 | +0.101 |
| ITALIAN (Manzoni) | +0.160 | +0.245 |
| NAIBBE | -0.009 | +0.042 |
| TIMM | -0.125 | +0.019 |
| Currier A / B (ZL) | -0.028 / +0.077 | not run |

**Replicated:** the Voynich gain is positive and larger than the Naibbe control's in both
configurations; Currier A is negative and Currier B positive; the generator control is at
the bottom. **Not replicated:** their ranking Voynich B < Macer Latin. In mine ZL > Caesar
Latin in both configurations (the Latin texts and pipelines differ - Macer Floridus is a
single-author verse treatise, Caesar is prose; their vocab is capped at 250, their split
is by folio, their sequences are paragraphs). The absolute values are not comparable
across pipelines: theirs 0.045, mine 0.108 (full) / 0.145 (cap 250). Their claim that the
Voynich gain is 8-10x the fabriquer4 generator is directionally consistent with my Timm
control being negative, but fabriquer4 itself was not run here.

## 8. Limitations

- The word-level HMM estimator fails its known-answer controls, and K selection is weakly
  identified (median validation gap to the second-best K: 0.004-0.015 bits). At the glyph
  level K = 16 was selected in every fold, so the grid boundary binds and the gains are
  lower bounds.
- Absolute HMM gain depends strongly on the configuration (vocabulary cap, smoothing,
  K); the cap-250 run shifts every corpus up by ~0.1 bits. Only orderings are robust.
- Corpora are matched on token count only. They differ in genre, period, vocabulary,
  word lengths and line lengths. LATIN and NAIBBE share one underlying text and are not
  independent. TIMM is a documented caricature, not the authors' generator.
- Bootstrap CIs resample held-out lines given the fitted models; they do not include
  training, restart or K-selection variance.
- The glyph-level result is about the EVA surface. EVA is a transliteration convention
  shared by construction with the Naibbe control, so "cipher-like" partly reflects the
  encoding; it does not identify an underlying mechanism.
- Section/topic heterogeneity is not controlled. The word-shuffle residual shows that the
  HMM gains from line-level vocabulary mixing, which a section mixture could also produce.
- The Currier A/B split compares 6,389 vs 13,264 held-out words (size confound).
- The full test-set K curve (a listed secondary analysis) was not computed; only the
  validation bits per K are stored.
- The word-level D0 failure is not a spuriously positive control: on the i.i.d. and
  bigram synthetics the HMM does *worse* than the baseline, and on the true-HMM synthetic
  its gain is positive but under-stated. Positive Voynich gains are therefore not
  manufactured, but a corpus-specific bias cannot be excluded.

## 9. Next test

1. **Fix the word-level estimator before using it:** re-run the pipeline with a fixed
   reference-style vocabulary (250) or stronger emission regularisation, and require the
   SYN_iid / SYN_bigram / SYN_hmm controls to pass at that configuration. If they pass,
   re-judge D2 on the word level.
2. **Separate line mixture from sequence grammar:** fit an explicit mixture-of-unigrams
   per line (or a line-level topic model) as a baseline. If it captures the +0.042
   shuffle residual, the HMM's word-level gain is line heterogeneity, not grammar.
3. **Page-held-out split:** hold out whole pages instead of lines, to remove same-page
   style leakage and measure generalisation to new pages.
4. **Widen the cipher family:** simple substitution, transposition and other verbose
   ciphers of the same Latin; find which reproduce the glyph-level high gain *and* the
   word-level bag structure.
5. **Inspect the HMM states** (Viterbi profiles) at the glyph level and compare the
   Voynich and Naibbe state inventories.

## 10. Reproduction and input hashes

```
md5 1b9c653b4194b6841cb2f010558de1c8  tmp/voynich-2026-12-16/ZL3b-n.txt
md5 0e7b3a6a3053c7d35a52feed8ff103de  tmp/voynich-2026-12-16/IT2a-n.txt
md5 1d5c6ec1bba888df4ac940377dc9d765  wave2/e1-bounds/data/latin_pg218.txt
md5 e41e911169bac728e2f763a8737b9131  wave3/c4-battery/data/pg45334_raw.txt
md5 2718b08d749c4b39b6bf38217cd5788d  wave2/e1-bounds/data/naibbe_ciphertext.txt
md5 494fe25e52fbad2c0b365157d99f1678  wave2/e1-bounds/data/timm_selfcitation.txt
```

Pipeline (from this folder):

```
python3 src/experiment.py --name word-ZL --level word --corpus ZL
python3 src/run_jobs.py batch1      # all main, cap-250, Currier, glyph and equal-letter runs
python3 src/run_jobs.py batch2      # shuffle controls (reuse the selected K of the main runs)
python3 src/aggregate.py            # writes data/summary.json and data/tables.md
```

Computing environment: Linux x64, Python 3.14, numpy 2.4.2, 8 cores.
