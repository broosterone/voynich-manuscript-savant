# M1 - Boundary ligatures: can glyph-shape merging at word boundaries produce S_dep?

Workstream M1, wave 22, "Voynich assault", 2026-12-17. Folder `wave22/m1-boundary-ligatures/`.
Pre-registration: `PRE-REGISTRATION.md`, sha256 `6a12e87e4986161cef2689d6e38024de37263f9d4f6f11635f39d66533afc620`
(three amendments, each written before the run it concerns; hashes in `data/prereg_hash.txt`).
No word of the manuscript is assigned a meaning.

## Résumé (français)

Nous testons si la fusion des formes au bord des mots (sandhi, ligature) peut produire la
dépendance de frontière S_dep = 0,180 bit mesurée dans le Voynich (ZL ; 0,166 en IT ; 0,032 en
latin). La dépendance est décomposée cellule par cellule sur la table des couples (dernier
glyphe du mot i, premier du mot i+1), puis attribuée à des ensembles de couples « fusionnables »
pré-enregistrés : identiques (M1), identiques plus y/i et m/n (M2), familles de formes (M3).
Résultat : les couples fusionnables portent une part **négative** de la dépendance (ZL -8,2 %,
IT -6,6 %) ; la paire dominante (y,q) en porte à elle seule 38,8 % ; le noyau non identique S
n'est pas détectable (p = 0,30 ; 5 occurrences). Même en fusionnant **tous** les bords M2, la
dépendance maximale reconstruite n'atteint que 0,065 bit, moins de la moitié de 0,180. Le
sandhi de formes n'est donc pas la cause principale. Contrôles : reproduction exacte des
valeurs de E1, accord de parsing avec B1, contrôles synthétiques.

## 1. Question

The within-line boundary dependency S_dep (last glyph of a word vs first glyph of the next)
is 0.180 bits in ZL, 0.166 in IT, 0.032 in Latin prose, 0.004 (Naibbe) and 0.005 (Timm-style)
in the two generators. Can shape merging at the boundary - a scribe joining, eliding or
assimilating the final shape of one word with the initial shape of the next - produce it?

If merging is the cause, the dependency must live in pairs whose shapes *can* merge. If it
is spread over pairs regardless of shape compatibility, merging is insufficient. This
criterion was pre-registered before any pair table was computed.

## 2. Data and method (summary; full definitions in the pre-registration)

- ZL3b-n.txt (EVA-) and IT2a-n.txt (EVA-T), parsed with the same IVTFF conventions and the
  same glyph rules as wave2/e1-bounds; Latin = Caesar, Gutenberg #218 (the E1 control file).
- S_dep: `Delta = I_obs - mean(I_perm)`, 999 within-line permutations of B, seed 20261217.
- Per-cell decomposition: `delta_ab = c_ab - mean(c_ab under permutation)`, summing exactly
  to Delta; share of a pair set M = `sum_M delta_ab / Delta`.
- Mergeable sets, fixed in advance: **M1** identical pairs; **M2** = M1 + {(y,i),(i,y),(m,n),(n,m)}
  (documented stroke-containment pairs); **M3** = M1 + all pairs inside the shape families
  LOOP {o,a,e,d,q,p,g}, ARCH {n,m,r,s}, STROKE {i,y,l,t,k,f,h}, CURVE {c,ch,sh}.
  Latin analogues L1/L2/L3.
- **S = M2 \ M1** is the shape-specific core: the only part of M2 that is mergeable *without
  being identical* (a plain copy or repetition mechanism also concentrates on the diagonal).

## 3. Known-answer controls

| control | result | verdict |
|---|---|---|
| K1 reproduce E1 | ZL 0.1800 (E1 0.1800), IT 0.1657 (0.1658), Latin 0.0319 (0.0318); n = 33,366 / 32,566 / 18,395 | pass |
| K2 parser = B1 | 0 mismatching loci out of 5,385 (ZL) and 5,215 (IT) | pass |
| P2 diagonal injection | copy B:=A on all boundaries, Delta 0.106: share_M1 = share_M2 = 1.43 | pass (>= 0.80) |
| P1 family injection | B := next glyph of A's family on M3\M1, Delta 0.144: share_M3 = 0.769, share_M2 = 0.001 | narrow miss (threshold 0.80), correct set |
| P3 S injection | resolving S pairs: no measurable effect (S has ~5 events) | uninformative (as anticipated) |
| K5 pure shuffle | Delta = 0.0004 bits (< 5 null sd) | pass |
| kernel calibration | random-bijection dependency, Delta 0.130: share_M2 = -0.070 | reference |

The first version of the positive control (`B := A` on M2) was a no-op because M2 is ~99%
identical pairs; it was replaced by P1/P2/P3 in Amendment 3, before those ran. P1 attributes
77% of the injected dependency to M3 and none to M2; it misses the 80% bar narrowly.

## 4. Results

### 4.1 Where the 0.18 bits live

The dependency is carried by a few strong affinities, none of them shape-mergeable:

| pair | ZL count | ZL expected | delta (bits) | share of Delta | IT count | IT expected |
|---|---|---|---|---|---|---|
| y -> q | 3,493 | 1,954.7 | 0.0699 | 38.8% | 3,491 | 1,975.7 |
| r -> a | 1,013 | 336.7 | 0.0407 | 22.6% | 944 | 308.1 |
| s -> a | 366 | 78.1 | 0.0220 | 12.2% | 305 | 67.6 |
| n -> ch | 1,319 | 944.7 | 0.0184 | 10.2% | 1,325 | 948.2 |
| n -> o | 1,615 | 1,212.0 | 0.0179 | 10.0% | 1,600 | 1,203.0 |

In ZL six pairs carry 50% of the dependency and 17 pairs 80% (338 non-zero cells); IT gives
five and 16 pairs with the same leading pairs. "Share of Delta" divides by the net Delta
0.180; measured against the sum of positive contributions instead, (y,q) is 20.7%.

None of the top 15 pairs is in M2. (y,q) is the most frequent boundary pair of the corpus
(10.5% of all boundaries) and is enriched 1.79x over independence. q is followed by o in
5,288 of its 5,416 non-final occurrences inside words (98%), so this is a class-level
affinity "words ending in y" -> "words beginning qo-", i.e. exactly the kind of pattern that
position grammar predicts.

### 4.2 Mergeable sets

| corpus | Delta | share M1 | share M2 (primary) | share M3 | mass M2 |
|---|---|---|---|---|---|
| ZL | 0.1800 | -0.082 | **-0.082** (p = 0.001) | +0.061 | 2.25% |
| IT | 0.1657 | -0.065 | **-0.066** (p = 0.001) | +0.105 | 2.30% |
| Latin | 0.0319 | -0.165 | -0.118 (L2, p = 0.19) | +0.169 (L3, p = 0.14) | 9.1% |

Mergeable pairs carry a *negative* share: they are depleted relative to independence, not
enriched. Identical pairs make 2.23% of ZL boundaries where independence gives 3.56%
(ratio 0.63); IT 2.28% vs 3.38% (0.67); Latin 5.65% vs 6.24% (0.91). The Voynich boundary
avoids identical shapes about twice as strongly as Latin. Because this depletion is
negative, it *reduces* Delta: with identical pairs at independence, ZL Delta would be ~0.195.
A scribe merging identical shapes would produce exactly such a depletion - but the merged
pair then reappears elsewhere, which the next test bounds.

### 4.3 Shape-specific core S

ZL: delta_S = -0.00007 bits (p = 0.30); IT: -0.00009 (p = 0.23); Latin: +0.0015 (p = 0.38).
S has 5 occurrences in ZL and 5 in IT, far below any usable power; all |delta_S| are below
the 0.005-bit floor. The S test is uninformative - not evidence for merging, not against it.

### 4.4 Maximal-merge upper bound (the decisive bound)

On a dependency-free base (ZL with B shuffled within lines), every M2 boundary is merged
(lambda = 1), under four outcome models, and the resulting Delta is measured:

| target | copy | resolve | shift | delete | max |
|---|---|---|---|---|---|
| M2 (documented pairs) | -0.001 | -0.001 | **0.065** | 0.038 | **0.065** |
| M3 (generous families) | 0.200 | 0.200 | 0.180 | 0.087 | 0.200 |

With the documented mergeable pairs, even merging *every* one of them can create at most
0.065 bits - 36% of the observed 0.180, below the pre-registered 0.09 ("cannot be the main
cause"). The generous M3 set can reach 0.18-0.20, but only in the copy/resolve models,
which produce share_M2 ~ 0.78 - the opposite of the manuscript's -0.08.

### 4.5 Latin comparison

Latin prose has S_dep = 0.032 bits, and its boundary pairs are not shape-concentrated either
(L2 share -0.118, p = 0.19). Its top pair is (t,q) - "et quod"-type syntax - the same kind of
grammatical bigram as (y,q) in the Voynich. Its dependency is spread over 21 pairs for 50%
(vs 6 in ZL). Latin with clean spaces behaves like the Voynich does: dependency from syntax,
none from shape.

### 4.6 Within-word control

Inside words (134,691 adjacent glyph pairs, Delta 1.06 bits) the mergeable diagonal is also
depleted (M2 share -0.25) - so anti-doubling is a general property of the writing, not a
boundary-specific sandhi. The M2-restricted boundary table (750 pairs) has a huge MI (1.88
bits vs 0.05 under a global shuffle) simply because selection on M2 selects the diagonal;
it is a selection artefact and carries no evidence about a merging process.

## 5. Verdict against the pre-registered rules

**R2 - sandhi insufficient.** All three R2 clauses fire, and R1 fails:

1. share_M2 = -0.082 (ZL) and -0.066 (IT), both <= 0.20. R1 needs >= 0.50.
2. The largest pair (y,q) is not in M2 and carries 38.8% of Delta (>= 25%).
3. |delta_S| = 0.00007 bits < 0.005 (and S is underpowered).

The maximal-merge bound independently gives 0.065 bits for M2, below the pre-registered
0.09 threshold. Under the pre-registered criteria, glyph-shape merging at word boundaries
cannot account for the 0.18-bit boundary dependency. At most a small fraction (~0.06 bits
in the most favourable shift model, all M2 boundaries merged) is not excluded.

## 6. Interpretation and limits

- What the dependency is: strong pairwise affinities between word-final and word-initial
  glyph *classes* - (y,q), (r,a), (s,a), (n,ch), (n,o) - reproduced in IT. This is the
  signature of position grammar / morphological class sequencing, not of shape contact.
- A *phonological* sandhi (allomorphy of the final glyph conditioned on the next word) is
  not excluded by this design - it would look like the (y,q) pattern. But that is not
  shape merging, and it would not be distinguishable from syntax without knowing the
  sounds.
- M sets are judgments about drawn shapes; M3 is deliberately generous to give the sandhi
  hypothesis the broadest target. The conclusion holds for M2 and, in profile, for M3.
- EVA glyphs are transliteration units, not strokes; ch/sh are already compounds. A merge
  that removes the word space entirely is invisible in this design (it deletes the
  boundary from the table); the shift/delete models of section 4.4 bound that case.
- The identical-pair depletion is real and boundary-strong (0.63 of independence) but is
  also present inside words; it is a property of the writing that deserves its own study,
  not evidence for boundary sandhi.

## 7. Files

- `PRE-REGISTRATION.md` (registered design, 3 amendments), `data/prereg_hash.txt` (hashes)
- `src/ivtff.py` (parser), `src/m1.py` (analysis), `src/run_all.sh`
- `data/results.json` (all statistics), `data/pairs_{ZL,IT,LATIN}.csv` (full pair tables with
  per-cell delta and M flags), `data/run2.log` (final run), `data/run.log` and
  `data/run_first.log` (earlier runs, kept as the record of the failed first positive
  control and of the pre-amendment control design).
