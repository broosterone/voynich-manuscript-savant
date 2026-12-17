# M4 - Medieval Latin abbreviation and the Voynich within-line boundary dependency

Workstream M4, wave 22, project *Voynich assault*, 2026-12-17. Folder `wave22/m4-abbreviations/`.
Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md) (sha256
`e152b77e52af270bc91307e5f0778c5b4cf7da4cf71d920f59d38e36fc4b2aa0`, written and hashed before any
S_dep value of this workstream was computed), plus [PRE-REGISTRATION_AMENDMENT_1.md](PRE-REGISTRATION_AMENDMENT_1.md)
(bootstrap-null simplification only). No word is assigned a meaning.

**Résumé (français).** La matrice de décision laissait l'hypothèse « sténographie / abréviations » comme
plausible mais jamais testée. Nous simulons un système d'abréviation latin médiéval documenté (suspension,
contraction par tilde, signes pour -bus, -que, -tur, -rum/-ur, per-/prae-/pro-, con-/com-/cum-, et) sur de la
prose latine (César ; réplication sur les Confessions d'Augustin), puis nous ré-expondons les formes abrégées
vers un alphabet fixe de type Voynich selon trois schémas (ré-expansion mécanique, informée, marques
conservées). La statistique pré-enregistrée est la dépendance de frontière intra-ligne S_dep (dernier glyphe
du mot i contre premier glyphe du mot i+1 ; Delta = I_observée − moyenne des permutations intra-ligne). Sous
le jeu de règles documenté, l'abréviation **ne rapproche pas** S_dep de la valeur du Voynich : elle le
diminue légèrement (César 0,0319 → 0,0220 bit ; réplication Augustin 0,0276 → 0,0214). Même la variante qui
conserve les marques comme glyphes plafonne à 0,041 bit (César) et 0,029 (Augustin), très loin de 0,180. Le résultat négatif est
robuste aux contrôles (troncature aléatoire appariée : 0,007-0,014 ; mélange intra-ligne : ~0).

## 1. Question and prior state

The synthesis decision matrix (`synthesis/f1-matrix/DECISION_MATRIX_FINAL.md`, "Shorthand") lists the
abbreviature hypothesis as **Plausible (untested)**, with the explicit missing evidence "any shorthand or
abbreviature control corpus (Tironian notes, medieval Latin abbreviation)". The Voynich text has a
within-line word-boundary dependency S_dep = 0.180 bits (ZL), against 0.032 for Latin prose and 0.004-0.005
for verbose ciphers and self-citation generators. Abbreviation is one of the few handwritten practices that
could in principle couple the end of one word to the beginning of the next: word endings collapse onto a
small set of conventional marks, and the next word's onset is written immediately after the mark.

Question: **can a documented medieval Latin abbreviation system, followed by re-expansion into a fixed
alphabet, raise S_dep from the Latin 0.032 toward the Voynich 0.180?**

Prior work used as context: wave2/e1-bounds (the S_dep definition and the Latin reference), wave7/g1
(position grammar), wave20/q56 (context-dependent abbreviation closed up to order 2), wave19/q47 (restart
conditions) and the synthesis matrix. This workstream is a simulation on Latin, not a claim about what the
Voynich is.

## 2. Data

| id | source (read-only) | size | cleaning |
|---|---|---|---|
| CAESAR | `wave2/e1-bounds/data/latin_pg218.txt` (md5 `1d5c6ec1bba888df4ac940377dc9d765`) | 20,547 words, 2,152 lines | per line `re.findall(r'[a-z]+', line.lower())`; exactly the E1 cleaning that produced S_dep = 0.0319 |
| AUGUSTINE | `wave12/p-historical-nulls/data/raw/gutenberg/pg33849.txt` (Project Gutenberg 33849, Confessiones) | 133,529 words, 13,834 lines | Gutenberg header/footer stripped, text from marker `^LIBER PRIMUS\.$`; NFD, combining marks dropped, lowercase, [^a-z]+ -> space |
| ZL | shared `tmp/voynich-2026-12-16/ZL3b-n.txt` (md5 `1b9c653b4194b6841cb2f010558de1c8`) | 4,420 lines with pairs, 33,366 pairs | project IVTFF parser, EVA greedy glyph split (`cth ckh cph cfh ch sh`) |
| TIMM | `wave2/e1-bounds/data/timm_selfcitation.txt` | 32,718 pairs | letters as units |

CAESAR is the primary corpus because its S_dep is the pre-existing Latin reference; AUGUSTINE is the
replication corpus. The ZL and Timm streams are known-answer controls.

## 3. Method

Everything below is fixed in the pre-registration.

### 3.1 Estimator

S_dep, exactly as defined in wave2/e1-bounds: for adjacent word pairs inside a line, A = last glyph of
word i, B = first glyph of word i+1; I_obs = plug-in mutual information in bits; null = 999 within-line
permutations of B (line membership preserved, RNG seed 20261217); Delta = I_obs - mean(I_perm);
normalised = Delta / min(H(A), H(B)); p = (1 + #{I_perm >= I_obs})/1000. Paired line bootstrap (499
resamples) gives the 99% interval of differences between conditions (amendment 1: the permutation null is
held fixed at its full-data value inside each resample).

### 3.2 Abbreviation rule set (scribe)

Applied in this order to each lowercase Latin word; first match wins within a step. Marks are single
symbols: `~` tilde, `3` = -que/-et sign, `9` = con-/-rum sign, `4` = -us sign, `5` = -bus flourish,
`6` = -tur flourish, `7` = p-stroke, `&` = et, `.` = suspension dot.

| step | rule | mark | example |
|---|---|---|---|
| 0 | nomina sacra: deus, dominus, iesus, christus, spiritus | ds dns ihs xps sps | deus -> ds |
| 0 | et | & | et -> & |
| 1.1 | -bus | 5 | omnibus -> omni5 |
| 1.2 | -que | 3 | atque -> at3 |
| 1.3 | -tur | 6 | appellantur -> appellan6 |
| 1.4 | -rum | 9 | quarum -> qua9 |
| 1.5 | -ur | 9 | (after -tur) |
| 1.6 | -us, -os | 4 | julius -> juli4 |
| 1.7 | -et | 3 | habet -> hab3 |
| 1.8 | vowel + m or n | ~ | bellum -> bell~ |
| 2.1 | per-, prae-, pro- | 7 | profectus -> 7fectus |
| 2.2 | con-, com-, cum- | 9 | consilium -> 9sili~ |
| 3 | suspension: form >= 10 symbols -> first 6 + dot | . | institutis -> instit. |

Rule applications over CAESAR (data/rule_applications.csv): 9,720 of 20,547 tokens abbreviated (47.3%),
1,567 suspended (7.6%), 0.50 marks per word; the most frequent marks are tilde (3,231 tokens), suspension
(1,419), -us (1,125), -que/-et (913), -rum/-ur (900), p-stroke (536), -bus (484), et (479). Mean word length
falls 6.00 -> 5.44 (mechanical expansion) and 5.09 (marks kept). On AUGUSTINE: 42.9% abbreviated, 6.2%
suspended, mean length 5.32 -> 4.83 / 4.57.

The rule set is a documented subset of the medieval Latin system, following Cappelli (1899), Trice Martin
(1910) and Lindsay (1915); it does not reproduce any one manuscript's usus scribendi.

### 3.3 Re-expansion schemes

- **V1 ABBR-MECH** (primary): each mark expands to its most frequent value: 5->bus, 3->que, 6->tur,
  4->us, ~->m, 7->per, &->et, .->nothing; 9->con at the start of a form, 9->rum elsewhere; ds->deus,
  dns->dominus, ihs->iesus, xps->christus, sps->spiritus.
- **V2 ABBR-ORACLE**: each mark expands to the exact substring it replaced (informed reader); the
  suspension dot still expands to nothing (truncated letters are unrecoverable).
- **V3 ABBR-STREAM**: no expansion; the abbreviated form itself is the token (marks written as glyphs).

### 3.4 Fixed alphabets

Glyph inventory: EVA units of ZL ordered by frequency: `o e y a d i ch l k r n t q sh s p m cth ckh f h cph g c ' cfh x b j v z u`.

- **ALPHA-B** (primary): the 23 most frequent ZL glyphs. Latin letters are ranked by frequency in the plain
  corpus (ties alphabetical) and zipped with them; further letters map to the 23rd glyph. For V3 the 9 marks
  map, in the fixed order `~ 3 9 4 5 6 7 8 .`, to the remaining ZL glyphs `c ' cfh x b j v z u`.
- **ALPHA-20** (Voynich-size, secondary): the 20 most frequent ZL glyphs; the 19 most frequent letters are
  distinct, all others map to glyph 20 (`f`). V3 is not run under ALPHA-20.

The mapping uses no S_dep value; under ALPHA-B it is nearly bijective (V0_ALPHA-B = V0_raw to four decimals).

### 3.5 Conditions, controls and inference

Per corpus: V0 plain, V1 mechanical, V2 informed, V3 stream, V4 random truncation (10 seeds, length
distribution matched to V1), V5 negative control (V1 words shuffled within lines).

Pre-registered criteria (primary endpoint D = Delta(V1) - Delta(V0) on CAESAR under ALPHA-B):

- **K1**: D >= 0.02 bits and the 99% paired-bootstrap CI lower bound > 0.
- **K2**: Delta(V1) >= 0.106 bits (half the Voynich-Latin gap).
- **K3**: Delta(V1) >= 0.148 bits (80% of the gap).
- **Specificity**: Delta(V1) above the 99th percentile of the 10 V4 seeds.
- **Robustness**: K1 also under ALPHA-20 (same sign, D >= 0.01).
- **Replication**: K1 also on AUGUSTINE.
- The claim is supported only if K1 passes on CAESAR with ALPHA-20 robustness and AUGUSTINE replication.
- Negative control V5 must satisfy Delta <= 0.005.


## 4. Results

All p-values below are permutation p-values (999 within-line permutations); "CI" is the 99% paired line-bootstrap interval of the difference (amendment 1). No number is transcribed by hand: the tables come from `src/summarize.py` output in `data/summary.md`.

### 4.1 Known answers (must pass before interpretation)

| corpus | Delta | normalised | pairs | p | expected | pass |
|---|---|---|---|---|---|---|
| ZL | 0.1800 | 0.0732 | 33,366 | 0.001 | 0.180 | yes |
| Latin raw (CAESAR) | 0.0319 | 0.0097 | 18,395 | 0.001 | 0.032 | yes |
| Timm generator | 0.0042 | 0.0012 | 32,718 | 0.001 | ~0.005 | - |

The estimator reproduces the two published reference values exactly.

### 4.2 CAESAR (primary corpus, 20,547 words)

| condition | Delta | norm | I_obs | null | H_A | H_B | V_A | V_B | p |
|---|---|---|---|---|---|---|---|---|---|
| V0_raw | 0.0319 | 0.0097 | 0.0530 | 0.0212 | 3.29 | 4.09 | 22 | 22 | 0.001 |
| V0_ALPHA-B | 0.0319 | 0.0097 | 0.0530 | 0.0212 | 3.29 | 4.09 | 22 | 22 | 0.001 |
| V1_ALPHA-B | 0.0220 | 0.0067 | 0.0444 | 0.0224 | 3.28 | 4.11 | 22 | 22 | 0.001 |
| V2_ALPHA-B | 0.0253 | 0.0074 | 0.0480 | 0.0226 | 3.41 | 4.09 | 22 | 22 | 0.001 |
| V0_ALPHA-20 | 0.0270 | 0.0082 | 0.0442 | 0.0172 | 3.29 | 4.00 | 19 | 19 | 0.001 |
| V1_ALPHA-20 | 0.0178 | 0.0054 | 0.0351 | 0.0173 | 3.28 | 4.02 | 19 | 19 | 0.001 |
| V2_ALPHA-20 | 0.0209 | 0.0062 | 0.0386 | 0.0177 | 3.40 | 4.00 | 19 | 19 | 0.001 |
| V3_ALPHA-B | 0.0408 | 0.0113 | 0.0699 | 0.0291 | 3.62 | 4.34 | 26 | 25 | 0.001 |
| V5_shuffle_ALPHA-B | -0.0022 | -0.0007 | 0.0197 | 0.0218 | 3.28 | 4.10 | 22 | 22 | 0.966 |
| V4_seed0_ALPHA-B | 0.0110 | 0.0029 | 0.0336 | 0.0226 | 3.85 | 4.09 | 23 | 22 | 0.001 |
| V4_seed0_ALPHA-20 | 0.0084 | 0.0022 | 0.0254 | 0.0171 | 3.83 | 4.00 | 19 | 19 | 0.001 |
| V4_seed1_ALPHA-B | 0.0112 | 0.0029 | 0.0328 | 0.0215 | 3.84 | 4.09 | 22 | 22 | 0.001 |
| V4_seed1_ALPHA-20 | 0.0079 | 0.0021 | 0.0245 | 0.0166 | 3.82 | 4.00 | 19 | 19 | 0.001 |
| V4_seed2_ALPHA-B | 0.0110 | 0.0029 | 0.0331 | 0.0221 | 3.84 | 4.09 | 22 | 22 | 0.001 |
| V4_seed2_ALPHA-20 | 0.0089 | 0.0023 | 0.0257 | 0.0168 | 3.82 | 4.00 | 19 | 19 | 0.001 |
| V4_seed3_ALPHA-B | 0.0114 | 0.0030 | 0.0338 | 0.0223 | 3.85 | 4.09 | 23 | 22 | 0.001 |
| V4_seed3_ALPHA-20 | 0.0079 | 0.0021 | 0.0246 | 0.0167 | 3.83 | 4.00 | 19 | 19 | 0.001 |
| V4_seed4_ALPHA-B | 0.0125 | 0.0032 | 0.0351 | 0.0226 | 3.86 | 4.09 | 23 | 22 | 0.001 |
| V4_seed4_ALPHA-20 | 0.0093 | 0.0024 | 0.0262 | 0.0169 | 3.83 | 4.00 | 19 | 19 | 0.001 |
| V4_seed5_ALPHA-B | 0.0136 | 0.0035 | 0.0359 | 0.0223 | 3.83 | 4.09 | 22 | 22 | 0.001 |
| V4_seed5_ALPHA-20 | 0.0107 | 0.0028 | 0.0276 | 0.0169 | 3.81 | 4.00 | 19 | 19 | 0.001 |
| V4_seed6_ALPHA-B | 0.0117 | 0.0030 | 0.0336 | 0.0220 | 3.85 | 4.09 | 22 | 22 | 0.001 |
| V4_seed6_ALPHA-20 | 0.0088 | 0.0023 | 0.0256 | 0.0168 | 3.83 | 4.00 | 19 | 19 | 0.001 |
| V4_seed7_ALPHA-B | 0.0103 | 0.0027 | 0.0323 | 0.0220 | 3.83 | 4.09 | 22 | 22 | 0.001 |
| V4_seed7_ALPHA-20 | 0.0080 | 0.0021 | 0.0248 | 0.0169 | 3.81 | 4.00 | 19 | 19 | 0.001 |
| V4_seed8_ALPHA-B | 0.0124 | 0.0032 | 0.0347 | 0.0222 | 3.84 | 4.09 | 23 | 22 | 0.001 |
| V4_seed8_ALPHA-20 | 0.0098 | 0.0026 | 0.0265 | 0.0167 | 3.82 | 4.00 | 19 | 19 | 0.001 |
| V4_seed9_ALPHA-B | 0.0115 | 0.0030 | 0.0340 | 0.0224 | 3.83 | 4.09 | 23 | 22 | 0.001 |
| V4_seed9_ALPHA-20 | 0.0092 | 0.0024 | 0.0261 | 0.0168 | 3.81 | 4.00 | 19 | 19 | 0.001 |

- Plain: V0 = 0.0319 (= the E1 Latin reference); ALPHA-B leaves it unchanged (0.0319), ALPHA-20 gives 0.0270.
- Mechanical abbreviation **lowers** S_dep: V1 = 0.0220, D = -0.0099 bits, CI [-0.0129, -0.0036].
- Informed expansion also lowers it: V2 = 0.0253, CI of V2-V0 [-0.0087, -0.0010].
- The most favourable abbreviation variant, marks kept as glyphs: V3 = 0.0408 (V3-V1 = +0.0187, CI [0.0143, 0.0294]) - still 4.4x below the Voynich value and below the K2 threshold.
- Random truncation with matched lengths: V4 range 0.0103-0.0136 (mean 0.0117).
- Negative control V5 (words shuffled within lines): -0.0022, as required.

### 4.3 AUGUSTINE (replication corpus, 133,529 words)

| condition | Delta | norm | I_obs | null | H_A | H_B | V_A | V_B | p |
|---|---|---|---|---|---|---|---|---|---|
| V0_raw | 0.0276 | 0.0080 | 0.0397 | 0.0121 | 3.47 | 4.07 | 25 | 25 | 0.001 |
| V0_ALPHA-B | 0.0276 | 0.0080 | 0.0394 | 0.0118 | 3.47 | 4.07 | 23 | 23 | 0.001 |
| V1_ALPHA-B | 0.0214 | 0.0063 | 0.0315 | 0.0101 | 3.41 | 4.07 | 23 | 23 | 0.001 |
| V2_ALPHA-B | 0.0241 | 0.0068 | 0.0349 | 0.0108 | 3.54 | 4.07 | 23 | 23 | 0.001 |
| V0_ALPHA-20 | 0.0231 | 0.0067 | 0.0321 | 0.0090 | 3.46 | 3.97 | 19 | 19 | 0.001 |
| V1_ALPHA-20 | 0.0170 | 0.0050 | 0.0246 | 0.0076 | 3.39 | 3.97 | 19 | 19 | 0.001 |
| V2_ALPHA-20 | 0.0196 | 0.0055 | 0.0278 | 0.0082 | 3.53 | 3.97 | 19 | 19 | 0.001 |
| V3_ALPHA-B | 0.0292 | 0.0081 | 0.0450 | 0.0158 | 3.62 | 4.29 | 26 | 26 | 0.001 |
| V5_shuffle_ALPHA-B | -0.0043 | -0.0012 | 0.0052 | 0.0095 | 3.41 | 4.08 | 23 | 23 | 1.000 |
| V4_seed0_ALPHA-B | 0.0077 | 0.0020 | 0.0164 | 0.0087 | 3.90 | 4.07 | 23 | 23 | 0.001 |
| V4_seed0_ALPHA-20 | 0.0061 | 0.0016 | 0.0127 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed1_ALPHA-B | 0.0073 | 0.0019 | 0.0161 | 0.0088 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed1_ALPHA-20 | 0.0058 | 0.0015 | 0.0126 | 0.0068 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed2_ALPHA-B | 0.0081 | 0.0021 | 0.0169 | 0.0088 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed2_ALPHA-20 | 0.0064 | 0.0017 | 0.0132 | 0.0068 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed3_ALPHA-B | 0.0075 | 0.0019 | 0.0162 | 0.0088 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed3_ALPHA-20 | 0.0060 | 0.0015 | 0.0127 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed4_ALPHA-B | 0.0077 | 0.0020 | 0.0165 | 0.0088 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed4_ALPHA-20 | 0.0061 | 0.0016 | 0.0129 | 0.0068 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed5_ALPHA-B | 0.0078 | 0.0020 | 0.0166 | 0.0088 | 3.90 | 4.07 | 23 | 23 | 0.001 |
| V4_seed5_ALPHA-20 | 0.0064 | 0.0016 | 0.0131 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed6_ALPHA-B | 0.0070 | 0.0018 | 0.0158 | 0.0088 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed6_ALPHA-20 | 0.0054 | 0.0014 | 0.0121 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed7_ALPHA-B | 0.0071 | 0.0018 | 0.0159 | 0.0088 | 3.90 | 4.07 | 23 | 23 | 0.001 |
| V4_seed7_ALPHA-20 | 0.0055 | 0.0014 | 0.0122 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed8_ALPHA-B | 0.0081 | 0.0021 | 0.0168 | 0.0087 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed8_ALPHA-20 | 0.0066 | 0.0017 | 0.0132 | 0.0067 | 3.86 | 3.97 | 19 | 19 | 0.001 |
| V4_seed9_ALPHA-B | 0.0075 | 0.0019 | 0.0163 | 0.0089 | 3.89 | 4.07 | 23 | 23 | 0.001 |
| V4_seed9_ALPHA-20 | 0.0059 | 0.0015 | 0.0127 | 0.0068 | 3.86 | 3.97 | 19 | 19 | 0.001 |

- Plain V0 = 0.0276; mechanical V1 = 0.0214, D = -0.0062, CI [-0.0077, -0.0050]; informed V2 = 0.0241; marks kept V3 = 0.0292 (V3-V1 = +0.0078, CI [0.0067, 0.0106]); random truncation 0.0070-0.0081; shuffle -0.0043.
- The direction and the null control replicate; the magnitude is smaller than on CAESAR.

### 4.4 Verdicts against the pre-registered criteria

| criterion | CAESAR | AUGUSTINE | verdict |
|---|---|---|---|
| K1: D >= 0.02 and CI lower bound > 0 | D = -0.0099, CI [-0.0129, -0.0036] | D = -0.0062, CI [-0.0077, -0.0050] | **fails, opposite sign** |
| K2: Delta(V1) >= 0.106 | 0.0220 | 0.0214 | **fails** |
| K3: Delta(V1) >= 0.148 | 0.0220 | 0.0214 | **fails** |
| Specificity: V1 > 99th pct of V4 | 0.0220 > 0.0136 | 0.0214 > 0.0081 | passes |
| ALPHA-20 robustness: D >= 0.01, same sign | D = -0.0092 | D = -0.0061 | **fails** |
| Replication of K1 | - | - | **fails** |

**Overall: NOT SUPPORTED.** The pre-registered claim that abbreviation moves S_dep toward the Voynich value is rejected; the measured effect goes the other way, with a 99% CI that excludes an increase of +0.02 bits on both corpora. The gap fraction attained by V1 is -0.07 (CAESAR) and -0.07 (AUGUSTINE): no part of the 0.032 -> 0.180 gap is closed.

## 5. Interpretation

- **Documented abbreviation does not create the Voynich boundary anomaly.** Both re-expansion schemes reduce S_dep in both corpora, and the effect is significantly negative, not merely null.
- **Decomposition.** After re-expansion the alphabet and its entropy are essentially unchanged (V_A = 22-23, H_A ~ 3.4), so the permutation null stays at its Latin level (0.0224 vs 0.0212); it is the observed mutual information that falls, from 0.0530 to 0.0444. Abbreviation destroys genuine boundary information rather than inflating a bias.
- **Why.** Latin's last-glyph/next-initial coupling is carried by full final morphemes and the following onset class. Abbreviation collapses final morphemes onto a handful of conventional marks; mechanical expansion then restores a *canonical* ending (every -bus word ends in -bus, every -et word ends in -que) that is at best weakly tied to the next word, and suspension amputates final letters outright.
- **The most favourable variant.** Keeping marks as glyphs adds new final symbols (V_A = 26), raising both I_obs (0.0699) and the null (0.0291); the net Delta 0.0408 is the highest abbreviation value reached, still 4.4x below 0.180. Even under this generous encoding, abbreviation is not a route to the Voynich value.
- **Specificity.** The documented rules outperform matched random truncation (0.0220 vs 0.0117 on CAESAR; 0.0214 vs 0.0076 on AUGUSTINE), so the ending-specific marks do carry some structure - but both controls remain below plain Latin.
- **Consistency with prior waves.** This extends wave20/q56 (no anomalously context-dependent expansion) and closes the "shorthand" row's missing control for the S_dep signature: on a documented abbreviation system, the signature moves away from the Voynich.

## 6. Limitations

- The Latin corpora are literary prose (Caesar, Augustine), not a medieval manuscript written with dense abbreviation; the abbreviation density here (43-47% of tokens, 0.44-0.50 marks/word) is a model, not a measurement.
- The rule set is a documented subset (Cappelli, Martin, Lindsay). A different usus scribendi, or a true shorthand such as Tironian notes, could behave differently; nothing here proves they cannot.
- The re-expansion schemes are simple models of a reader; the mechanical one is deliberately naive.
- S_dep is a single statistic; the Voynich anomaly profile includes other features that were not optimised against.
- Line lengths differ between Latin and ZL; no recut to Voynich line lengths was run.

## 7. Files and reproducibility

- `PRE-REGISTRATION.md` (frozen, hash in `data/pre_registration.sha256`), `PRE-REGISTRATION_AMENDMENT_1.md` (bootstrap null).
- `src/`: `ivtff.py` (project parser, copied), `corpora.py`, `abbrev.py` (rules and expansions), `alphabet.py`, `sdep.py` (estimator and paired bootstrap), `run_experiment.py`, `summarize.py`.
- `data/`: `results_CAESAR.json`, `results_AUGUSTINE.json`, `results.json` (merged), `summary.md`, `v4_seeds.csv`, `rule_applications.csv`, `descriptives.json`, run logs.
- Reproduce: `python3 src/run_experiment.py CAESAR` then `... AUGUSTINE` then `python3 src/summarize.py` (deterministic, seed 20261217; the runner is resumable).
