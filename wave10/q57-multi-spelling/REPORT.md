# Q57 Multi-spelling repertoire - REPORT

Wave 10, workstream Q57, 2026-12-16. Controlled investigation of the Voynich
manuscript (Beinecke MS 408). **No decipherment, no translation.** Every form is
an unread string. Companion to `PRE-REGISTRATION.md` (written before any target
statistic was computed).

## Résumé (français)

La question Q57 demande si un répertoire à plusieurs graphies par mot reste possible malgré l'ancien rapport de répétitions. Par énumération exacte, nous confirmons que la mesure de répétition R n'est pas invariante sous un répertoire non bijectif : sur 6 246 petits cas, R monte 2 580 fois et descend 2 634 fois (étendue 0 à 2,5). Sur des textes réels, aucune division des mots en plusieurs graphies ne porte le latin au niveau du Voynich (R <= 0,32 contre 1,04-1,16), mais une fusion des variantes à distance d'édition 1 le fait (R = 0,98) : R ne peut donc pas écarter les répertoires non bijectifs. Enfin, les paires de formes voisines du Voynich partagent leur contexte significativement plus que des paires aléatoires appariées (Delta = 0,050 pour ZL, 0,055 pour IT), au-delà du latin et de l'italien (0,006-0,013) et au niveau d'un témoin multi-graphies calibré. La question reste ouverte, avec un indice en faveur du répertoire multiple.

## 1. Question and source

Q57, from the parallel project's open-questions map:
"The earlier repetition report does not rule out a repertoire with several
spellings per word; study 104 bounds only exact copies of precise texts."

Original source: `docs/PISTES.md`, "Pistes des 8 et 9 decembre" (line 134):
"L'ancien rapport de repetitions ne suffit pas a ecarter un repertoire avec
plusieurs graphies par mot. Les conditions de l'etude 104 bornent les copies
exactes de textes precis."

Two supporting reports were fetched read-only from `alxbouchard/voynich-research`
and are stored in `data/`:
- `research/2026-12-16-repertoire/RAPPORT.md` + `PROTOCOLE.md`: the repetition
  study. Its measure R = identical neighbours / expected under permutation is
  invariant under renaming, and the report originally claimed a multi-spelling
  repertoire could only lower R. A rectification of 2026-12-14 withdrew that
  claim (counter-example: ratios 0, 1 and 3 for one clear six-word sequence;
  over 5,832 small cases R rose 2,112 times and fell 2,508 times).
- `research/2026-12-14-codes-et-passages/RAPPORT.md`: study 104, which excludes
  passages copied **exactly** from one reference with a **stable** value per
  group. A multi-spelling repertoire violates the stable-value premise, so
  study 104 does not bound it.

The question is therefore a logical gap in the source project, not a claim about
the manuscript's content.

## 2. Data

All inputs are read-only. Voynich: `tmp/voynich-2026-12-16/ZL3b-n.txt` (ZL) and
`IT2a-n.txt` (IT), IVTFF 2.0, paragraph lines only, clean tokens
`^[a-z]{1,20}$`, lowercased. References already in this workspace:
LATIN-AUG (Augustine, Confessiones), LATIN-CAE (Caesar, Gallic Wars),
ITALIAN (Manzoni, I promessi sposi), TIMM (Timm/Schinner-style self-citation
text), NAIBBE-C (Naibbe cipher output, a known multi-spelling cipher).

| corpus | tokens | types |
|---|---:|---:|
| ZL | 34,780 | 6,983 |
| IT | 34,411 | 7,069 |
| LATIN-AUG | 138,655 | 22,662 |
| LATIN-CAE | 23,597 | 6,325 |
| ITALIAN | 233,180 | 24,558 |
| TIMM | 38,000 | 13,128 |
| NAIBBE-C | 11,554 | 3,320 |

## 3. Methods (summary; full plan in PRE-REGISTRATION.md)

**R** (exact source protocol): within each page, adjacent equal pairs divided by
the expected count under a uniform permutation of the page's words,
Expected = sum_w v_w(v_w-1)/n, counts aggregated before division. Voynich: 9,000
words per Currier language (page header `$L`), real pages. Other texts: 9,000
tokens cut into 150-token pages. Verified against the source's
`proof-by-example.json` ("aabab" -> 0.625, "aabcB" -> 2.5).

**Transformation families** (applied to LATIN-AUG; sensitivity on LATIN-CAE and
ITALIAN): splitting (random k = 2, 3, 5; frequency-ranked; context-dependent),
merging (edit-distance-1 components; random merges with the same component-size
profile; 4-letter stems), and a combination.

**Context interchangeability**: for edit-1 type pairs with both frequencies
>= 10, cosine of pooled neighbour-count profiles, compared with random type
pairs frequency-matched on **both** members' frequency deciles (2,000 draws).
Delta = median(observed) - median(null). The null was pre-registered as
matching only the rarer frequency; that version failed its own shuffle control
(ZL shuffled Delta = 0.066, Latin shuffled 0.093), so both-frequency matching
was adopted and the shuffle controls then collapsed to about 0 (ZL 0.001,
Latin -0.001). Both versions are reported below.

## 4. Results

### 4.1 Study 1 - exact enumeration (the premise)

All repertoires of sequences of length 5 over {a,b} with 1-2 spellings per word
in {x,y,z}: 6,246 cases. R ranges from 0.0 to 2.5; against the identity
repertoire R increases in 2,580 cases, is equal in 1,032 and decreases in 2,634.
The source's correction is confirmed: R is not invariant under non-injective
repertoires, and neither direction dominates. (The source's own enumeration
used a different case set: 5,832 cases, 2,112 up, 2,508 down.)

### 4.2 Study 2 - can a repertoire reach the Voynich's R?

Voynich replication (9,000 words per language, real pages):

| corpus | R | obs | exp | pages | types |
|---|---:|---:|---:|---:|---:|
| ZL-A | **1.042** | 81 | 77.7 | 95 | 2,708 |
| ZL-B | **1.149** | 91 | 79.2 | 44 | 2,194 |
| IT-A | **1.154** | 90 | 78.0 | 96 | 2,762 |
| IT-B | **1.163** | 92 | 79.1 | 44 | 2,230 |

These are the source's published values (1.04 / 1.15 / 1.15 / 1.16): exact
replication.

References at the same setting: LATIN-AUG 0.144, LATIN-CAE 0.000, ITALIAN 0.087,
NAIBBE-C 0.404, TIMM 12.29 (see limitation below).

Transformations of LATIN-AUG (9,000 tokens, 150-word pages):

| transformation | R | types |
|---|---:|---:|
| identity | 0.144 | 3,580 |
| split random k=2 / 3 / 5 | 0.222 / 0.199 / 0.084 | 4,279 / 4,669 / 5,230 |
| split frequency-ranked k=2..10 | 0.098 - 0.144 | 3,580 - 3,954 |
| split context-dependent k=2 | 0.184 | 4,227 |
| **merge edit-1 components** | **0.984** | **2,290** |
| merge random, same sizes | 0.793 | 2,290 |
| merge 4-letter stems | 0.314 | 1,673 |
| split (ranked, k=5) then merge edit-1 | 0.946 | 2,818 |

Merging edit-1 components turns 9 observed adjacent repeats into 2,366 (out of
8,999 adjacent pairs) while the expectation rises from 62.7 to 2,404.9: a
natural Latin text acquires the Voynich's R. The same merge gives R = 0.926 on
ITALIAN and 0.965 on LATIN-CAE. Splitting alone never exceeds 0.313 (exploratory
top-m splits included), so the pre-registered SPLIT-ZIPF readout gives
**k* = unreachable -> "R strongly constrains pure split repertoires"**. The
merge family is the inverse direction of non-injectivity; it reaches 0.984,
6% below the lowest Voynich value (1.042) with a type count within the
pre-registered +/-20% (2,290 vs 2,708).

Block-size diagnostic (exploratory, not pre-registered): the Voynich-Latin gap
is not a page-size artefact. At 30 / 150 / 9000-token blocks: ZL-A 1.00 / 1.16 /
1.57, LATIN-AUG 0.12 / 0.14 / 0.20.

### 4.3 Study 3 - context interchangeability of near-variant pairs

Delta = median cosine(edit-1 pair) - median cosine(matched random pair), with
bootstrap 95% CI over pairs:

| corpus | pairs | Delta | 95% CI | version 1 Delta |
|---|---:|---:|---|---:|
| **ZL** | 2,045 | **0.050** | [0.037, 0.063] | 0.094 |
| **IT** | 2,086 | **0.055** | [0.039, 0.069] | 0.103 |
| LATIN-AUG | 2,495 | 0.006 | [-0.008, 0.023] | 0.044 |
| LATIN-CAE | 443 | 0.010 | [-0.010, 0.033] | - |
| ITALIAN | 2,775 | 0.013 | [-0.003, 0.031] | 0.039 |
| TIMM | 5,486 | 0.013 | [0.011, 0.014] | 0.013 |
| NAIBBE-C | 262 | 0.024 | [-0.018, 0.073] | 0.061 |
| HOM-2 (calibration) | 183 | 0.012 | [-0.014, 0.042] | 0.038 |
| HOM-3 | 169 | 0.020 | [-0.001, 0.040] | 0.023 |
| HOM-5 | 191 | 0.037 | [0.009, 0.053] | 0.024 |

Pre-registered verdict, applied to ZL: Delta_Voy = 0.050 exceeds both natural
references (max 0.013) and at least half of the multi-spelling calibration
(0.5 x 0.012 = 0.006) -> **"multi-spelling-like"**. IT gives the same verdict.

The calibration is weak at 9,000 tokens for sparsity reasons: in HOM-2 only
51 of 183 edit-1 pairs are true variants and many profiles are disjoint. The
median cosine of *known* same-word variants in HOM-2 is 0.226 at a matched
34,780 tokens (0.324 on the full text), and the edit-1 Delta at 34,780 tokens is
0.043 - the same order as the Voynich's 0.050. So the Voynich's near-variants
are as contextually interchangeable as in a genuine multi-spelling text, and
clearly more than in Latin or Italian.

### 4.4 Study 4 - ZL vs IT, a real many-to-many spelling map

4,118 shared loci; 2,952 lines with equal token counts; 33,738 aligned clean
pairs: 78.2% identical, 4.6% at edit distance 1, 17.2% farther. The map is truly
many-to-many: 1,289 ZL types have more than one IT spelling and 1,441 IT types
more than one ZL spelling. Yet R is nearly unchanged between the two readings
(ZL 1.042 / 1.149, IT 1.154 / 1.163): R is empirically robust to a real
spelling-variation map of this size.

## 5. What this says about Q57

- The premise is correct: R can move up or down under a multi-spelling
  repertoire (exact enumeration; real-text transformations).
- In the specific direction "several spellings per word" (splitting), R is in
  fact **strongly constraining**: no split of a natural text comes close to the
  Voynich's 1.04-1.16 (maximum 0.313).
- But a non-injective repertoire in the other direction (several words per
  spelling) does reach the Voynich's R (0.98), so **R cannot rule out
  non-injective repertoires in general**. The source report's conclusion that
  the Voynich "behaves like the no-message generator" on this measure is not a
  discriminator: a natural text with a suitable non-injective repertoire does
  the same.
- Study 104 remains conditional on stable group values and does not bound
  multi-spelling repertoires either.
- The context test gives the first positive indication that the Voynich's
  edit-1 near-variants behave like alternative spellings of one word more than
  in Latin or Italian. This is consistent with, but not proof of, a
  multi-spelling repertoire: morphology and the rigid syllable grammar can do
  the same.

Net answer: **Q57 remains open; the multi-spelling repertoire is not excluded,
and the context structure mildly favours it, but no observation in this study
identifies it.**

## 6. Limitations

- Edit distance 1 in EVA is not a phonological distance; ZL and IT use
  different alphabets.
- Context similarity cannot separate "same word, several spellings" from
  "morphologically related words".
- The TIMM sample available here is a self-citation text from wave 2, not the
  sample of the source report: R = 12.3 here against 0.89 there, so the Timm
  line is not comparable across projects.
- The edit-1 merge contains a 712-type giant component (chained through short
  words), so the merge result demonstrates possibility, not a plausible
  repertoire.
- The Latin and Italian references are three works, not a balanced panel.
- The Currier language split relies on page header tags.
- HOM calibration is sparse at 9,000 tokens; its Delta is a lower bound.

## 7. Next test

Fit a **constrained multi-spelling model with held-out prediction**: allow each
Voynich word up to k spellings whose choice is a function of the local context
(previous glyph or word), fit k and the choice rule on 80% of the pages, and
predict the spelling of held-out occurrences. Compare held-out context
similarity and predicted-variance with the Timm generator, HOM-k Latin and
natural-language controls. A repertoire that predicts held-out spelling choices
better than these controls would be the first direct evidence for Q57; failure
would bound k.

## 8. Reproduction

`src/ivtff.py` (parser), `src/corpora.py`, `src/repertoire.py` (R, edit-1 pairs,
context cosine), `src/study1_enum.py`, `src/study2_transforms.py`,
`src/study2b_blocksize.py`, `src/study2c_splits.py`, `src/study3_context.py`
(one corpus per call), `src/study4_zl_it.py`. Outputs in `data/`
(`study1_enum.json`, `study2_transforms.json`, `study2c_splits.json`,
`study3_context_v2.json`, `study4_zl_it.json`; the superseded first-null
version is `study3_context.json`). All source texts read-only.
