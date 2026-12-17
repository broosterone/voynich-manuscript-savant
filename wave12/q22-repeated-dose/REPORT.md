# Q22 · A dose repeated several times in one preparation

**Résumé (français).** Q22 demande si une dose répétée plusieurs fois dans une seule préparation donne une prédiction moins dépendante de l'emplacement du dernier mot. Nous testons si une unité répétée dans une préparation pharmaceutique se comporte comme une dose : son contexte gauche (quantités supposées) devrait être plus stéréotypé que son contexte droit (ingrédients). Le test a été pré-enregistré avant mesure, avec permutations intra-ligne, contrôles de puissance et réplication sur ZL, IT et GC. Résultat : aucune asymétrie au niveau du groupe entier (E1 ; ZL p = 0,232), alors que les extrémités de caractères des voisins montrent une asymétrie robuste (E3 ; ZL p = 0,0005, IT et GC p = 0,0005) qui apparaît aussi dans les sections non pharmaceutiques. Aucune dose n'est identifiée ; le cadre posologique pré-enregistré est rejeté pour ce dessin (puissance 100/100 sur l'effet implanté).

## 1. Question and source

Q22 is entry S141 of the open-question register of the parallel project
`alxbouchard/voynich-research` (docs/PISTES.md, "Après l'étude 141",
2026-12-15, repo state *open*):

> "La clôture des notices ne donne pas de nom ou de formule traduite. Une dose
> répétée plusieurs fois dans une seule préparation offrirait une prédiction
> moins dépendante de l'emplacement du dernier mot."

In study 141 the tested prediction concerned the **last word** of a recipe
(a closing formula). Q22 proposes to use a **dose repeated several times
inside one preparation** instead: repetition gives several internal
positions, so the evidence no longer hinges on a single final position.

Source files fetched read-only from the repository for context:
- research/2026-12-15-fin-des-recettes/RAPPORT.md, PROTOCOLE.md, METHODS.md (study 141);
- research/2026-12-15-poudres-et-mesures/RAPPORT.md (study 142, repeated weights);
- docs/PISTES.md (the register entry).

Study 141 found no repeated final pairs among 261 starred paragraphs and
showed that this zero is banal; its final-marker detector failed calibration.
Study 142 rejected the template "one group repeated eight times with three
adjacent repeated quantities" and showed that its looser no-space variant is
ambiguous under a first+last-letter control. **These paragraphs are not
untouched data**; this study asks a different, pre-registered question.

## 2. Data

Three public transcriptions of Beinecke MS 408, shared read-only inputs
(never modified):

| Edition | File | Section used | Preparations |
|---|---|---|---:|
| ZL (EVA, Zandbergen–Landini 3b) | ZL3b-n.txt | f103r–f116v (pharmaceutical) | **285** |
| IT (EVA-T, Takahashi 2a) | IT2a-n.txt | f103r–f116v | **289** |
| GC (v101, Currier 2a) | GC2a-n.txt | f103r–f116v | **321** |

A **preparation** is one IVTFF paragraph delimited by the explicit markers
`<%>` (open) and `<$>` (close). The ZL and IT counts match the inventory of
study 141 exactly (285 / 289), so the units are the same as the Codex's.

Reading rules, fixed before measurement: inline comments removed; a token is
*readable* if it contains none of `? [ ] { } ( ) ! ' "` and does not start with
`@` or `&`. Uncertain tokens are barriers: adjacency is counted only between
consecutive readable tokens of the same run. Commas are ordinary separators in
the primary reading and barriers in a robustness reading. In the pharma section
97.4 % (ZL), 99.7 % (IT) and 98.4 % (GC) of tokens are readable.

## 3. Method (pre-registered; full text in PRE-REGISTRATION.md)

**Hypothesis H1 (dose frame).** If `w` is a dose unit, the token before each
occurrence is a quantity (small closed class) and the token after is an
ingredient (open class). Pooling the occurrences of `w` in the section, the
left context should be more stereotyped than the right context:

`T = mean_w [ div_R(w) − div_L(w) ]`, with `div_L = (#distinct left neighbours)/m_w`,
`div_R` likewise, `m_w` = occurrences with both neighbours readable.

Inclusion: `m_w ≥ 3` and at least one paragraph instance with ≥ 3 occurrences
of `w` (the "repeated several times" condition). Three endpoints, same T:
**E1** whole-token neighbours, **E2** final character, **E3** final bigram.
Primary family {E1,E2,E3} on ZL, one-sided, Bonferroni α = 0.05/3 = 0.0167.

**Null:** 2,000 within-run permutations (each run's token multiset is fixed;
local associations are destroyed), seed 220141, whole pipeline recomputed per
draw. `p = (1 + #{T_null ≥ T_obs})/(B+1)`.

**Power arms** (100 trials, seed 220142): 20 random units per trial whose left
neighbours are replaced by quantity tokens from a q-token set: A strong (q=3,
all occurrences), B weak (q=3, 30 %), C diluted (q=6), D null implant (random
token from the paragraph). Requirement: A detected ≥ 80/100; D ≤ 5/100.

**Decision rule:** H1 is supported only if E1 passes Bonferroni on ZL and
replicates in IT (same sign, p < 0.05). It is rejected for this design if the
power requirement is met and no endpoint passes. Secondary endpoints (k ≥ 5,
stem units, IT/GC, section contrasts, positional profile) are reported with
their own labels and are not family-wise corrected.

## 4. Results

### 4.1 Primary endpoints (ZL, exact tokens, k ≥ 3, B = 2000)

| Endpoint | T | units | p (one-sided) | null mean ± sd | Bonferroni q98.33 |
|---|---:|---:|---:|---:|---:|
| E1 whole token | **+0.00375** | 69 | **0.2324** | +0.00013 ± 0.00471 | +0.01021 |
| E2 final char | **+0.02323** | 69 | **0.0015** | +0.00007 ± 0.00655 | +0.01379 |
| E3 final bigram | **+0.04100** | 69 | **0.0005** | +0.00017 ± 0.00996 | +0.02079 |

E2 and E3 pass Bonferroni; **E1, the endpoint named by the decision rule, does
not** (p = 0.2324).

### 4.2 Replication and third transcription

| Edition | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| ZL | +0.00375 (0.2324) | +0.02323 (0.0015) | +0.04100 (0.0005) |
| IT | +0.01019 (0.0130) | +0.02073 (0.0010) | +0.04227 (0.0005) |
| GC | −0.00757 (0.8941) | +0.03675 (0.0005) | +0.08078 (0.0005) |

The character-level asymmetry (E2/E3) replicates in both other editions; E1
does not (IT positive uncorrected, GC negative).

### 4.3 Secondary endpoints on ZL

| Variant | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| k ≥ 5 (22 units) | +0.00823 (0.1548) | +0.01303 (0.0040) | +0.03061 (0.0010) |
| stem units (70) | +0.00134 (0.4056) | +0.02599 (0.0020) | +0.05059 (0.0010) |
| commas split (69) | +0.01084 (0.0200) | +0.01826 (0.0080) | +0.04781 (0.0010) |

All variants agree: no whole-token effect, a positive character-level effect.

### 4.4 Section contrast (ZL, B = 500, descriptive)

| Section | E1 T (p) | E2 T (p) | E3 T (p) |
|---|---|---|---|
| herbal (236 prep.) | −0.00495 (0.8363) | +0.01748 (0.0399) | +0.01249 (0.1557) |
| balneological (90) | +0.01255 (0.0339) | +0.01819 (0.0080) | +0.04504 (0.0020) |
| zodiac (71) | −0.00759 (0.8663) | +0.02061 (0.1018) | +0.03588 (0.0499) |
| pharma (285) | +0.00375 (0.2324) | +0.02323 (0.0015) | +0.04100 (0.0005) |

The E3 asymmetry in the pharmaceutical section (+0.041) is indistinguishable
from the balneological one (+0.045): the character-level effect is **not
specific to preparations**.

### 4.5 Positional profile of repeated units (S6, ZL pharma, 226 instances)

Under a uniform placement of k occurrences among n positions, the expected
counts are: first occurrence at the preparation's first position 12.6
(observed **2**), last occurrence at the last position 12.6 (observed **9**).
Repeated units avoid the opening strongly and the closing mildly; they are
interior vocabulary, not opening formulae.

### 4.6 Power and negative control (100 trials per arm, E1)

| Arm | Detected / 100 | mean T |
|---|---:|---:|
| A strong q=3 | **100** | +0.20329 |
| B weak 30 %, q=3 | **100** | +0.05495 |
| C diluted q=6 | **100** | +0.19492 |
| D null implant | **2** | −0.00235 |

The power requirement (≥ 80/100 in arm A) is met with 100/100; the implant
family is detected even at 30 % of occurrences. The null-implant false-positive
rate (2/100) is at the nominal level (1.67 expected at the threshold).

## 5. Decision against the pre-registered rules

- **H1 is not supported and is rejected for this design**: the gate endpoint
  E1 fails on ZL (p = 0.2324 > 0.0167) while the power requirement is met
  (100/100). A whole-token closed class of quantity words around repeated units
  is excluded at the implanted effect size.
- E2/E3 pass Bonferroni in ZL and replicate in IT and GC. This is a **robust
  but non-specific** finding: the neighbours' final characters on the left are
  more stereotyped than on the right, in every section tested, with the same
  size in balneological paragraphs. It is consistent with general EVA
  morphology (grammatical particles preceding the repeated word), not with a
  demonstrated dose notation. **No word is given a meaning.**

## 6. Limitations

- "Preparation" is a transcription paragraph, not a verified recipe; the
  section boundaries are conventional.
- Units are exact EVA tokens; segmentation, homographs and allographs blur the
  notion of "the same unit". The stem variant (trailing i/l removed) covers
  only one fused-quantity shape.
- The permutation null is exchangeable text, not a language model: a real
  grammar can produce context closure for non-dose reasons (indeed it does).
- IT and GC observe the **same** manuscript; they are not independent copies.
  GC uses a different token alphabet (v101), so token-level values are not
  comparable across editions, only within-edition patterns.
- Power was calibrated on a specific implant family; a rarer or differently
  fused dose structure could escape. The secondary endpoints are not
  family-wise corrected.
- The character-level asymmetry is left unexplained beyond "general
  morphology"; this study does not locate its cause.

## 7. Next test

An **independent indication of where a dose starts** is still missing (the
conclusion of study 142). The most useful next step is a generative control of
the E2/E3 asymmetry: train character-level Markov models on non-pharmaceutical
Voynich text (and on the no-message generators of this project) and ask
whether they reproduce the observed left/right final-character concentration.
A residual pharma-specific excess would then justify a targeted test on the
high-repeat preparations (max repeat ≥ 8, 5 preparations in ZL) with a model-based
generator. Without such an independent anchor, further template searches in the
same starred paragraphs would only multiply ambiguous indicators.

## 8. Files

- `PRE-REGISTRATION.md` — thresholds, endpoints, null, decision rules (written before measurement).
- `src/parse_ivtff.py`, `src/readability.py`, `src/feasibility.py`, `src/feasibility2.py` — parsing and aggregate feasibility.
- `src/q22.py` — the pre-registered pipeline (stages main/robust/sections/power).
- `data/summary_all.json` — all result numbers; `data/permutation_null_ZL.csv` (2000 draws × 3 endpoints); `data/positional_instances_ZL.csv`; `data/run_all.log`.

Reproduce with `python3 -B src/q22.py all` (Python 3.14, standard library only;
~65 s; seeds 220141–220143 fixed in the script).

*No decipherment claim is made. Negative results are part of the deliverable.*
