# Q30 - Does the directed-assembly test evaluate more complex programs?

Workstream Q30, wave 17, Voynich assault, 2026-12-17. Folder `wave17/q30/`.
No word of the manuscript is assigned a meaning anywhere in this workstream.

## Résumé (français)

L'étude 133 du projet Codex ne reconnaît le générateur de Timm que 2 fois sur 50, alors qu'une injection simple est retrouvée 50 fois sur 50 : un programme témoin ne vaut que si la méthode le reconnaît. Nous réimplémentons la statistique d'assemblage orienté à deux sources et l'appliquons, préenregistrement fait, à une famille de programmes de complexité croissante et à trois générateurs de nos vagues. La méthode reconnaît une injection exacte dès 2 % de cibles, tolère 20 % de fautes sur les fragments copiés, mais perd toute sensibilité à 50 % de fautes, dès que les donneurs ne sont plus adjacents, ne sont plus dans la même ligne, ou quand la copie est à source unique. Aucun des trois générateurs (caricature de Timm, Schwartz, remplissage de lignes) n'est reconnu, bien que l'injection y soit retrouvée 20/20 : la mesure fonctionne sur ces textes, mais ces programmes n'ont pas l'empreinte cherchée. Ce qui manque : le vrai programme Java de Timm, un programme de même topologie plus réaliste, ou un détecteur adapté à la copie à source unique.

## Question and sources

Q30 in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from PISTES "Après l'étude 133":
"S133: the test does not evaluate more complex programs; a control program is
only worth something if the method recognises it."

Study 133 (`research/2026-12-15-sens-de-copie/` of the parallel Codex-built
project, fetched read-only from raw.githubusercontent.com/alxbouchard/voynich-research):
a directed two-source assembly footprint recovered the planted direction 50/50
on a Naibbe ciphertext injection, with 0/50 in the matched negatives; Torsten
Timm's published self-citation generator was recognised only 2/50 times (40
required), so no elimination of that process was possible.

Our relevant waves: `wave2/e1-bounds` (Timm/Schinner-style caricature),
`wave3/c5-schwartz` (Schwartz generator), `wave5/c7-ciphers` (seven cipher
and generator families), `wave8/h1-line-filling` (packing generators). Their
batteries include positive controls and calibration, but none measured the
study-133 detector.

## Data

- Base text for injections: `wave5/c7-ciphers/data/corpora/NAIBBE.txt`
  (Naibbe verbose homophonic ciphertext of Latin; 2,659 lines, 81,418 words).
- `wave1/b1-corpus/data/tokens_zl.jsonl` (ZL tokens, line lengths) for the
  generators.
- 60 generated corpora under `data/corpora/`: 20 each from
  `wave2/e1-bounds/src/timm_schinner.py` (documented caricature, **not** the
  authors' Java code), `wave3/c5-schwartz/src/schwartz.py` (calibrated
  parameters p_reuse=0.375, p_copy=0.15, e=0.20), and a line-filling packing
  generator (LF-CUT: ZL unigram lexicon, each line filled to its observed EVA
  width). Seeds 20261217-20261236.

## Method

The statistic is an operational reimplementation of the study-133 protocol
(`src/q30lib.py`): target = any word of 4-8 characters at any rank; split a|b
with at least 2 characters each side; for each distance d in 1..3, row above =
line i-d and row below = line i+d, both requiring at least 3 consecutive pairs;
opportunity rejected if either row already contains the whole target. For a row
with m pairs: a = pairs whose first word starts with a, b = pairs whose second
word ends with b, c = pairs with both; contribution c - a*b/m. Per opportunity:
mean over splits of (above - below). Blocks of 29 lines, 41 blocks (1,189 lines)
per measurement, Z = sum(block D)/sqrt(sum(block D^2)), threshold 2.326 (the
protocol's fixed value), net rate = 1000*sum(D)/opportunities.

Documented deviations from the Codex protocol: no page geometry or missing
fields (synthetic texts are one continuous page); fragment index up to length 6
(the protocol injection uses 2-4); the exclusion of rows containing the target
is implemented as a substring test (a strengthening); the Timm-style condition
uses our caricature, not the authors' program. Our injection follows the
protocol text: donors from the previous 3 lines, source row uniform among rows
with at least 3 valid donor pairs, pair uniform, left/right lengths uniform
2..min(4, donor length), donors read from the original text.

## Pre-registration

`PRE-REGISTRATION.md` was written before the final runs (the only prior run was
a 580-line feasibility check: NEG Z = 0.03, SPLICE-10 Z = 3.98, SPLICE-2
Z = 2.59). Fixed decision rules:

1. Calibration gate: NEG and WHOLEWORD each <= 2/20 detections; SPLICE-10 must
   reach >= 15/20.
2. A condition is "recognised" at >= 15/20 measurements with Z >= 2.326.
3. Q30 is answered affirmatively for a class if one of E, F, G, H, J, K, L is
   recognised while the gate holds; otherwise it is not closed and we state the
   measured boundary and what is missing.

Twenty replicates per condition; for each replicate r the 1,189-line window is
[0:1189] (even r) or [1189:2378] (odd r) of NAIBBE.

## Results

All values are in `data/summary.csv` and `data/results_*.json`; Z threshold
2.326; net rate per 1000 opportunities.

| Condition | Program | Detected | Median Z | Median net rate |
|---|---|---:|---:|---:|
| NEG | none (base) | 0/20 | -0.57 | -0.44 |
| SPLICE-10 | two-source, same row, adjacent, exact, 10% | **20/20** | 5.87 | +13.35 |
| SPLICE-2 | as above, 2% | **20/20** | 3.11 | +2.89 |
| SPLICE-0.5 | as above, 0.5% | 0/20 | 0.50 | +0.42 |
| SPLICE-EDIT20 | 10%, 20% per-char edits | **20/20** | 4.14 | +4.04 |
| SPLICE-EDIT50 | 10%, 50% per-char edits | 0/20 | 0.32 | +0.23 |
| SPLICE-FARPAIR | second donor 2-4 words away | 0/20 | -1.36 | -1.18 |
| SPLICE-TWOLINE | donors in two different rows | 0/20 | -0.01 | -0.01 |
| WHOLEWORD-10 | single donor copied whole | 0/20 | -0.30 | -0.24 |
| TIMM as-is | timm_schinner caricature | 0/20 | -0.07 | -0.02 |
| TIMM + SPLICE-10 | measurement check | **20/20** | 5.67 | +12.16 |
| SCHWARTZ as-is | Schwartz procedure | 0/20 | -0.76 | -0.64 |
| SCHWARTZ + SPLICE-10 | measurement check | **20/20** | 5.52 | +11.77 |
| LFCUT as-is | line-filling packing | 0/20 | 0.34 | +0.32 |
| LFCUT + SPLICE-10 | measurement check | **20/20** | 5.27 | +12.43 |

Implementation check: reversing the line order of a SPLICE-10 corpus gives
Z = -5.797870130897672 against Z = +5.797870130897673, |sum| = 8.9e-16
(`data/impl_check.json`).

## Controls and validity

- **Positive control**: SPLICE-10 is recognised 20/20 with Z between 5.60 and
  6.02, so the gate passes and the measurement has power on this base text.
- **Negatives**: NEG 0/20 (Z -0.61/-0.52; the 20 values reduce to two distinct
  values because the window alternates and no injection is random) and
  WHOLEWORD 0/20. The nominal threshold is not inflated on this base text.
- **Measurement on generated texts**: the same injection into the TIMM,
  SCHWARTZ and LFCUT corpora is recognised 20/20 in each, so the 0/20 as-is
  results are not a measurement failure on those texts.
- The statistic is defined by an average over partner permutations, not an
  independence assumption; the Z threshold is an operational convention, and
  detection rates here are empirical.

## Interpretation

The detector has a sharp sensitivity window, tied to the exact two-source,
same-row, adjacent, character-aligned footprint:

- exactness: tolerated at 20% per-character edits (20/20) but lost at 50%
  (0/20);
- abundance: recognised at 2% of eligible targets (20/20), lost at 0.5%
  (0/20);
- structure: lost when the two donors are not adjacent (FARPAIR; the median Z
  is negative because the marginal correction over-subtracts when the left
  donor is present without its successor), when they sit in different rows
  (TWOLINE), or when the copy is single-source (WHOLEWORD).

Applied to our complex generator corpora, the method recognises none of them
(0/20 each), while it recognises an implanted simple splice in the very same
texts (20/20 each). This reproduces, on our caricature, the verdict of study
133 on the real Timm generator (2/50): the program does not leave this
footprint. It is not evidence that these programs are absent from the
manuscript, nor that the manuscript was produced by them.

An exploratory whole-word directed-repeat probe (post-hoc, `src/explore_matched.py`,
`src/explore_matched2.py`) also failed to recognise the generators (0/20 at
d <= 3 and 0/20 at d <= 10 restricted to words of count <= 5; median Z about
0.9 and -0.3 respectively for TIMM). Recognising single-source self-citation
therefore needs a model of the program's actual source distribution, not a
small tweak of the two-source footprint.

## Answer to Q30

Under the pre-registered rule, Q30 is answered **affirmatively for one class**:
the method does evaluate a more complex program than the pure splice when that
program keeps the same topology with moderate noise (SPLICE-EDIT20, 20/20).

For the control programs that motivated the question, Q30 is **not closed**:
none of TIMM, SCHWARTZ or LFCUT is recognised, and the structural variants
(FARPAIR, TWOLINE, WHOLEWORD) are not either. Exactly what is missing:

1. the authors' real Timm Java program in our harness (we used the wave-2
   caricature; study 133 already reports 2/50 for the real one);
2. a generator with the same two-source footprint but non-character units,
   rejections, recursion and enough exact surviving fragments - that is the
   untested part of "more complex programs";
3. a detector matched to single-source or multi-source copying (our naive
   directed repeat probe did not achieve it);
4. independent annotation of copy events in a real text, which no synthetic
   control provides.

## Limitations

Synthetic base text (a ciphertext of Latin), not the manuscript; no page
geometry, gaps or hands; an operational reimplementation with the deviations
listed above; 20 replicates give a coarse rate (15/20 = 75%; a true rate of 0.5
would reach the bar with probability about 0.02, a true rate of 0.9 with about
0.99); the generators are our own implementations, not the authors' programs;
the Z threshold is a convention, calibrated here only by NEG.

## Reproduction

```sh
python3 -B src/run_generators.py schwartz 0 20   # also timm, lfcut
for c in NEG SPLICE-10 SPLICE-2 SPLICE-0.5 SPLICE-EDIT20 SPLICE-EDIT50 \
         SPLICE-FARPAIR SPLICE-TWOLINE WHOLEWORD-10 TIMM SCHWARTZ LFCUT; do
  python3 -B src/run_experiment.py $c
done
python3 -B src/summarize.py
python3 -B src/impl_check.py
```

## Files

- `PRE-REGISTRATION.md` - fixed before the final runs.
- `src/q30lib.py` - statistic and injection family.
- `src/run_generators.py`, `src/run_experiment.py`, `src/summarize.py`,
  `src/impl_check.py`, `src/explore_matched.py`, `src/explore_matched2.py`.
- `data/corpora/*.txt` - 60 generated corpora.
- `data/results_*.json`, `data/summary.csv`, `data/summary.json`,
  `data/impl_check.json`, `data/explore_matched.json`.
