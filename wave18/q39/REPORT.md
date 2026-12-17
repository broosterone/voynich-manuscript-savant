# Q39 - Separating the length effect from sign repetition, per transcription - REPORT

Workstream Q39, wave 18, Voynich assault, 2026-12-17.
Folder: **wave18/q39/**. Pre-registration: **PRE-REGISTRATION.md** (written
before any distance was computed; Amendment 1 documents the switch to the 2021
reference set after the anchor diagnosis and before any rank result). No word is
assigned a meaning anywhere.

## Abstract (French)

Nous separons, pour sept lectures du manuscrit (Reddy, ZL et IT en caracteres ou
en unites composees, GC v101), la part des longueurs et celle de la repetition des
signes dans la distance de profil de Hauer et Kondrak a l'hebreu. La longueur
domine partout (50 a 75 % de la distance) ; il subsiste une part de repetition
bien plus faible qu'un rearrangement au hasard des memes signes (0 essai sur 200
ne fait mieux). Mais le rang de l'hebreu a longueur egale passe de 1 pour les
lectures en caracteres a 36-39 apres fusion des unites composees : ce qui
subsiste depend de la transcription, et rien n'y designe une langue.

## Question

Codex register Q39 (**docs/PISTES.md**, after study 124):

> Les 43 pages publiees rendent possible une verification distincte de la proximite
> des langues. Separer l'effet de longueur de celui de la repetition des signes et
> mesurer ce qui subsiste selon la transcription.

The Codex study 125 applies the Hauer-Kondrak (2016) repetition-profile method:
each word is reduced to the sorted multiset of its character multiplicities
(FCC89 -> 2,1,1,1) and texts are compared by the Bhattacharyya distance between
pattern distributions. Its own report decomposes the distance to Hebrew for one
Reddy reading (total 0.0202137 = length 0.0123830 + within-length 0.0078306) and
notes that Hebrew's equal-length rank moves between 1 and 53 depending on the
reading. Q39 asks to do the decomposition per transcription and measure what
remains.

## Data and readings

| corpus | file | tokens kept |
|---|---|---|
| RK | voy.b.paged.wds (Reddy 2011, 43 pages; SHA-256 matches queries.csv) | 17,597 raw / 17,496 clear |
| ZL | ZL3b-n.txt (EVA-) | 30,061 |
| IT | IT2a-n.txt (EVA-T) | 34,411 |
| GC | GC2a-n.txt (v101, case preserved) | 31,953 |

Readings: RK-raw, RK-clear (groups with * dropped), ZL-char, ZL-unit, IT-char,
IT-unit (composite EVA units cth ckh cph cfh ch sh iii ii eee ee merged greedily
into one symbol each), GC-v101. Strict token rule as pre-registered (P-type
lines, no uncertain reading, no comma-adjacent group).

References: the 380 UDHR training texts of the 2021 HistoCrypt archive
(SHA-256 83c09550..., the set the Codex study used), Hebrew = udhr-heb.txt.tra;
SeedLing's 388 files are the pre-registered sensitivity set. 352 references are
eligible for the equal-length distance - the same number the Codex report gives.

## Method

For query profile p and reference profile q: B_P = sum_k sqrt(p_k q_k),
B_L = the same on length marginals; d_total = -ln B_P, d_length = -ln B_L,
d_within = -ln(B_P/B_L), exactly additive. Equal-length distance:
-ln((B_3+B_4+B_5+B_6)/4), requiring 20 reference and 10 query observations at
each length. Implemented independently (src/q39lib.py) and validated against the
published anchor and against the original Perl program.

## Results

### 1. Anchor - exact replication

RK-raw vs Hebrew: total 0.020213669872514904 vs published
0.020213669872514838 (difference 6.6e-17); length and within agree to 6e-17 and
3e-17. The original Perl driver run unmodified on the same inputs gives
0.0202136698725148. The implementation and the reference set are therefore the
published ones.

### 2. Main table, per transcription (Hebrew reference)

| reading | tokens | d_total | d_length | d_within | within share | equal | rank total | rank within | rank equal |
|---|---|---|---|---|---|---|---|---|---|
| RK-raw | 17,597 | 0.02021 | 0.01238 | 0.00783 | 38.7% | 0.00376 | 1 | 1 | 1 |
| RK-clear | 17,496 | 0.02008 | 0.01247 | 0.00761 | 37.9% | 0.00378 | 1 | 1 | 1 |
| ZL-char | 30,061 | 0.04016 | 0.02863 | 0.01153 | 28.7% | 0.00282 | 2 | 1 | 1 |
| ZL-unit | 30,061 | 0.03991 | 0.02030 | 0.01962 | 49.2% | 0.01644 | 2 | 47 | 39 |
| IT-char | 34,411 | 0.03727 | 0.02602 | 0.01124 | 30.2% | 0.00277 | 1 | 1 | 1 |
| IT-unit | 34,411 | 0.03769 | 0.02022 | 0.01746 | 46.3% | 0.01436 | 2 | 44 | 36 |
| GC-v101 | 31,953 | 0.03309 | 0.02492 | 0.00818 | 24.7% | 0.00640 | 2 | 8 | 9 |

Length is the larger component in every one of the seven readings (50-75% of the
distance; 61.3% for RK-raw, exactly the published ratio). A within-length
repetition residual remains everywhere (0.008-0.020 units).

### 3. Verdicts, by the pre-registered rules

| reading | LENGTH-DOMINATED (d_L >= d_W) | equal-length label |
|---|---|---|
| RK-raw | yes | REPETITION-SURVIVES (rank 1) |
| RK-clear | yes | REPETITION-SURVIVES (rank 1) |
| ZL-char | yes | REPETITION-SURVIVES (rank 1) |
| ZL-unit | yes (0.02030 vs 0.01962) | AMBIGUOUS (rank 39) |
| IT-char | yes | REPETITION-SURVIVES (rank 1) |
| IT-unit | yes (0.02022 vs 0.01746) | AMBIGUOUS (rank 36) |
| GC-v101 | yes | REPETITION-SURVIVES (rank 9) |

- **TRANSCRIPTION-SENSITIVE**: equal-length ranks span 1 to 39 (range 38 > 20).
- **Overall: PARTIAL** - not every reading is REPETITION-WEAK (so length does not
  fully explain the Hebrew affinity) and not every reading is
  REPETITION-SURVIVES (so it does not survive everywhere either).

The decisive fact is the split inside the table: the *same manuscript text*
read in characters keeps Hebrew at rank 1 (ZL, IT) or 9 (GC), while merging
composite EVA units - a pure spelling convention, ch, sh, ee as one sign -
pushes Hebrew to rank 36-39. The residual is not a property of the manuscript
that a transcription settles; it is a property of the unit convention.

### 4. What the residual is not - nearest languages at equal length

| reading | top-5 at equal length |
|---|---|
| RK-raw | heb 0.00376, kri 0.00552, ckb 0.00679, fra 0.00719, cnh 0.00783 |
| ZL-char | heb 0.00282, fra 0.00749, prv 0.00790, rmy 0.00796, ven 0.00845 |
| ZL-unit | bho 0.00270, hsb 0.00273, kea 0.00445, guj 0.00503, mar 0.00623 |
| IT-unit | hsb 0.00276, bho 0.00308, kea 0.00440, guj 0.00540, mag 0.00579 |
| GC-v101 | kri 0.00230, fra 0.00510, mag 0.00544, roh 0.00560, hsb 0.00561 |

Hebrew is one of a cluster, not a unique match: Krio, Bhojpuri, Upper Sorbian,
Kabuverdianu, French, Romani appear as often as Hebrew. The profile cannot see
*which* sign repeats (C1), so these are similarities of word-shape statistics,
not of language.

### 5. Controls

| control | result |
|---|---|
| C1 sign-substitution invariance | max absolute difference 0.0 - passes |
| C2 within-word shuffle (pre-registered) | **vacuous**: every shuffle has the same profile (mean = p05 = min = observed). The profile is a multiset of multiplicities, preserved by any within-word permutation |
| C3a Hebrew shuffled within words | d_length ~ 1e-16, d_within ~ -2e-16 - vacuous for the same reason |
| C3b Hebrew + one novel sign per word | d_length 0.0791 > 0, d_within 0.0415 (descriptive only) |
| C4 English / Latin controls | Hebrew is 3.4-10x closer than English or Latin in every reading (e.g. RK-raw 0.0202 vs 0.1476 and 0.1938; equal-length 0.0038 vs 0.0189 and 0.0351) |

C2 and C3a were designed wrongly: a within-word shuffle cannot change a
multiset of multiplicities. This negative is reported as such. The question C2
meant to ask was answered by a corrected, clearly **exploratory** control (not
pre-registered): signs are reallocated across word boundaries, preserving every
word length and the global sign frequencies but destroying within-word
repetition.

| reading | observed d_within | 200 cross-word shuffles: mean | p05 | min | shuffles below observed |
|---|---|---|---|---|---|
| RK-raw | 0.00783 | 0.06415 | 0.06236 | 0.06014 | 0 / 200 |
| ZL-char | 0.01153 | 0.04979 | 0.04834 | 0.04698 | 0 / 200 |
| IT-char | 0.01124 | 0.04973 | 0.04852 | 0.04794 | 0 / 200 |
| GC-v101 | 0.00818 | 0.04273 | 0.04146 | 0.04086 | 0 / 200 |

So the within-length residual is far smaller than chance rearrangement of the
same signs into the same lengths: it is a real structure, in all four
transcriptions. That structure resembles many languages, and its strength
depends on unit conventions.

## What was established, what is missing, why no further progress from text alone

Established:

- The length/repetition decomposition of the Hauer-Kondrak distance to Hebrew is
  computable per transcription and is exactly additive; the published Reddy
  anchor replicates to 1e-16.
- Length is the majority component in all seven readings (50-75%). The
  repetition residual is 25-49% and is real beyond chance (cross-word shuffle
  control, p < 1/200).
- The apparent Hebrew affinity of the residual is transcription-dependent:
  rank 1 for the character readings, 9 for GC, 36-39 after merging composite EVA
  units. The unit convention alone moves the rank by ~35 places.
- The residual is not language-specific: several unrelated languages are as
  close as Hebrew, and the Codex study itself found 30 no-message copyist
  simulations that pass the same Hebrew test.

Missing:

- A reference set independent of the UDHR translations (all languages share one
  document, one style, and translations of one text).
- Any link between the profile statistic and a cipher or a key: the profile
  ignores which sign repeats and in what order (C1 and C2 show this exactly).
- An external prediction: something the profile implies outside the profile
  itself (a readable word, a sign value, a plaintext passage).

Why no further progress from text alone: the statistic is invariant under sign
relabeling and within-word permutation, so no additional text-side test can
distinguish a Hebrew reading from any other language with the same shape
statistics; the only remaining text-side lever is the unit convention, which
demonstrably changes the answer. The text can tell us that the Voynich word-shape
profile resembles Hebrew's more than most UDHR languages - and that this
resemblance is mostly length, partly shape, and equally shared by languages that
have nothing to do with Hebrew. It cannot do more without an external key.

## Relation to our earlier waves

The register maps Q39 to wave8/h2-length and wave8/h3-gc. They concern a
different statistic (adjacent-word dependence, not word-shape profiles) and are
consistent with the picture here only in the broad sense: H2 found that
conditioning on adjacent word lengths leaves 86% of the ZL glyph-boundary
dependence (length explains at most 14%; IT replicates), and H3 showed the
position verdicts replicate on GC. H2's length conditioning was not run on GC.
Neither result identifies a language either.

## Limitations

- The 2021 reference files are UDHR translations; the Hebrew reference is 1,275
  words, so equal-length cells at lengths 3-6 are thin (eligibility 352/380).
- Our ZL/IT/GC readings cover all P-type lines (30-34k tokens), not the 43-page
  subset (15-17k) of the Codex table; ranks are therefore not directly
  comparable in value, only in pattern.
- Unit conventions are not neutral: EVA multigraphs are typographic conventions,
  v101 merges different things, and the profile depends on all of it.
- The decomposition is exact algebra, but "length" and "repetition" are not
  causal factors: the within term still weights lengths by the samples.
- The corrected C2 control is exploratory (post hoc), as labelled.
- No conclusion about meaning, language or cipher follows, in either direction.

## Files and reproduction

- **PRE-REGISTRATION.md**, **REPORT.md**
- **src/**: ivtff.py (parser from wave8/h3-gc), q39lib.py (profile, distance,
  decomposition), analyze.py (all readings x all references), controls.py
  (pre-registered controls), explore_shuffle.py (corrected exploratory control),
  verdicts.py (rule-based verdicts, anchor check), summary.py (tables),
  explore.py (token-rule counts).
- **data/**: ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt (read-only copies),
  voy.b.paged.wds, udhr/ (SeedLing, 388), refs2021/ (380 .tra), results.json,
  results_seedling.json, controls.json, controls_exploratory.json,
  verdicts.json, token_counts_*.json.

```bash
cd wave18/q39/src
python3 analyze.py 2021      # main: all readings against the 2021 references (~4 s)
python3 analyze.py seedling  # sensitivity reference set
python3 controls.py         # pre-registered controls
python3 explore_shuffle.py  # corrected exploratory shuffle control
python3 verdicts.py         # verdicts + anchor
python3 summary.py          # tables
```

Seed 20261217 for every shuffle. Python standard library only.
