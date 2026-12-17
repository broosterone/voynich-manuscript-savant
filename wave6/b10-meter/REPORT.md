# B10 meter: line lengths, syllable proxy and line-final constraints in the Voynich text

Workstream B10 of the Voynich assault, 2026-12-16. Folder: wave6/b10-meter/.
Pre-registration: PRE-REGISTRATION.md, written before any length statistic was computed.
No word is assigned a meaning anywhere in this workstream.

## Question

Do Voynich lines behave metrically? Concretely: are line lengths more regular
and more quantized ("preferred lengths") than prose laid out as lines, and are
line-final words constrained in the way verse finals are? The comparison is
against Latin prose and Latin hexameter from Project Gutenberg.

## Data

| corpus | source | usable lines | clean tokens |
|---|---|---|---|
| Voynich ZL (primary) | ZL3b-n.txt, P-type loci only | 4,077 | 34,627 |
| Voynich IT (replication) | IT2a-n.txt, P-type loci only | 4,084 | 34,359 |
| Voynich GC | GC2a-n.txt, v101 alphabet | 21 | 107 |
| Latin prose: Caesar | Gutenberg 218, De Bello Gallico I-IV | 227 paragraphs | 19,731 |
| Latin prose: Sallust | Gutenberg 7402, Catilina + Jugurtha | 180 paragraphs | 21,763 |
| Latin hexameter: Vergil, Aeneid | Gutenberg 227 | 9,792 verse lines | 63,145 |
| Latin hexameter: Vergil, Georgics | Gutenberg 231 | 2,167 verse lines | 14,044 |

Voynich lines are paragraph loci with at least 2 tokens matching ^[a-z]+$ and at
least 80% countable tokens. GC leaves only 21 usable lines under the EVA clean
rule because v101 uses a different alphabet, so GC gets no verdict here. The
Aeneid extraction recovers 9,792 lines against the poem's 9,896, a good sign
that verse lines were not merged or lost.

## Method

Syllable proxy: maximal vowel runs per token (EVA vowels a,e,i,o,u; Latin
a,e,i,o,u,y with "qu" reduced to "q"). This is a proxy, not a phonological
syllable count; it ignores elision and hiatus. Validation on hexameter: median
14 syllables per line, IQR 1, main mass 12-17, which passes the pre-registered
check (median in 13-17, IQR <= 3).

Latin prose is joined into one stream and greedily re-wrapped at a character
width chosen so that mean characters per line equal the Voynich mean (53
characters for ZL/IT). Hexameter keeps its real line breaks. Three signatures
were pre-registered: S1 regularity (CV of syllables per line), S2 preferred
lengths (effective number of lengths N_eff = exp(entropy) against a layout
null), S3 line-final constraint (Cramer's V of final vs middle syllable
counts). Thresholds and the composite rule are in PRE-REGISTRATION.md.

## Results

### 1. Line-length distributions

| corpus | lines | words/line mean (CV) | syllables/line mean (CV) | N_eff | top-3 share | mode |
|---|---|---|---|---|---|---|
| ZL | 4,077 | 8.49 (0.353) | 10.91 (0.410) | 17.64 | 0.237 | 14 |
| IT | 4,084 | 8.41 (0.346) | 10.95 (0.408) | 17.66 | 0.234 | 14 |
| Caesar, fixed wrap | 2,741 | 7.20 (0.153) | 16.87 (0.088) | 6.14 | 0.701 | 17 |
| Sallust, fixed wrap | 2,978 | 7.31 (0.140) | 17.14 (0.087) | 6.11 | 0.684 | 17 |
| Caesar, ragged wrap | - | - | - (0.384) | 23.83 | - | - |
| Sallust, ragged wrap | - | - | - (0.383) | 24.13 | - | - |
| Aeneid | 9,792 | 6.45 (0.150) | 14.50 (0.082) | 4.70 | 0.794 | 14 |
| Georgics | 2,167 | 6.48 (0.144) | 14.53 (0.074) | 4.45 | 0.808 | 14 |

The Voynich syllable distribution is broad: its most common length (14) holds
only about 8% of lines, and the top three lengths hold 23.7%. Hexameter puts
79-81% of lines on three lengths. Even Latin prose wrapped at the same width
puts 68-70% on three lengths.

### 2. Regularity (pre-registered S1)

CV of syllables per line is 0.410 (ZL) and 0.408 (IT), against 0.088 for
fixed-width prose and 0.080 for hexameter. Under the pre-registered formula,
S1 is **inconclusive**: the rule required CV(prose) >= CV(verse) + 0.01, and
0.088 vs 0.080+0.01 just fails. The raw numbers are not ambiguous in substance,
though: the Voynich is about five times more variable than either control (4.7x prose, 5.1x verse). When prose
is wrapped ragged-right with the actual Voynich line-width distribution, its CV
is 0.384 (Caesar) and 0.383 (Sallust), i.e. the Voynich (0.410) is slightly
*more* variable than manuscript-like prose and five times more variable than
hexameter. There is no excess regularity.

### 3. Preferred lengths (pre-registered S2)

N_eff of syllable counts: ZL 17.64, IT 17.66, hexameter 4.66, prose 6.16,
layout null 8.11 (tight greedy wrap of the Voynich word stream at width 53).
The pre-registered ratio is 17.64/8.11 = **2.18**, far above the 0.95
prose-like threshold and nowhere near the verse-like requirement
(N_eff <= 1.25 x 4.66 = 5.83). Verdict: **prose-like**, in the sense of no
preferred-length structure.

A layout-preserving null (same multiset of line character lengths, shuffled
assignment, breaks at word boundaries) gives 17.05 [16.86, 17.24] for ZL and
17.02 [16.83, 17.21] for IT. The observed N_eff is *above* this null, i.e. the
real lines are slightly less peaked than pure character fitting predicts. For
calibration, the same null gives 6.58 for the Aeneid against an observed 4.70,
and 7.30 for Caesar against 6.14: the metric does detect the metrical
compression of verse (29% below the character null), while the Voynich goes the
other way (+3.4%).

### 4. Line-final constraint (pre-registered S3)

| corpus | V (syllables) | V (char length) | V (last 2 chars) | final syll mean | middle | penultimate | r(final, rest) |
|---|---|---|---|---|---|---|---|
| ZL | 0.079 | 0.109 | 0.341 | 1.27 | 1.29 | 1.28 | +0.067 |
| IT | 0.084 | 0.124 | 0.346 | 1.25 | 1.32 | 1.30 | +0.065 |
| Caesar | 0.055 | 0.068 | 0.045 | 2.36 | 2.22 | 2.32 | -0.533 |
| Sallust | 0.049 | 0.055 | 0.034 | 2.35 | 2.25 | 2.33 | -0.471 |
| Aeneid | 0.314 | 0.298 | 0.209 | 2.37 | 2.04 | 2.80 | -0.340 |
| Georgics | 0.300 | 0.277 | 0.200 | 2.33 | 2.07 | 2.84 | -0.328 |

By syllable count, the Voynich final word is not special: V = 0.079 (ZL),
bootstrap CI [0.063, 0.095], against prose 0.049 and hexameter 0.311. The
pre-registered score is r = (0.079-0.049)/(0.311-0.049) = **0.11**: prose-like.
The position profile is flat (first 1.33, second 1.24, middle 1.29, penult 1.28,
last 1.27 syllables). Hexameter shows the expected cadence instead: the
penultimate word averages 2.80 syllables versus 2.04 in the middle (+37%), and
98% of its final words are 2-3 syllables.

The picture changes for ending identity: the final-vs-middle V on the last two
characters is 0.341 (ZL) and 0.346 (IT), p ~ 0, versus 0.045/0.034 in prose and
0.209/0.200 in hexameter. So the Voynich line end is a strongly constrained
*morphological* slot (corroborating B6's line-final suffix grammar, V = 0.113
there), but it is not a constrained *metrical* slot: the final word does not
occupy a fixed length or syllable position. Cross-language V magnitudes on
different ending inventories are indicative only; the within-corpus
final-vs-middle contrast is the valid part.

Compensation tells the same story. Fixed-width prose has r(final, rest) = -0.53
because a long final word forces a shorter rest (a layout artifact; ragged
prose gives -0.15 to -0.08). Hexameter gives -0.34 because the final foot is
fixed while the total varies. The Voynich gives +0.07: no compensation at all.

### 5. Pre-registered verdicts

| corpus | S1 regularity | S2 preferred lengths | S3 final constraint | composite |
|---|---|---|---|---|
| ZL | inconclusive | prose-like | prose-like | **prose-like** |
| IT | inconclusive | prose-like | prose-like | **prose-like** |

### 6. Robustness (exploratory, labelled post hoc)

- IT replicates ZL on every measure (CV 0.408, N_eff 17.66, V 0.084).
- Excluding paragraph-final short lines: ZL n = 3,353, CV 0.375, N_eff 17.18,
  V 0.086; IT n = 3,329, CV 0.374, N_eff 17.19, V 0.092. Unchanged.
- y counted as a vowel in EVA: ZL syllables/line 13.87, CV 0.392, N_eff 21.39,
  V 0.035. Unchanged in direction.
- Word-shuffle null (same words-per-line multiset): ZL observed N_eff 17.64 vs
  18.27 [18.02, 18.49]. The small reduction is not robust to the character-based
  null above and is an order of magnitude smaller than the verse effect.

## Verdict

**Not metrical.** The Voynich line behaves like ragged-right prose in every
length statistic: CV of syllables per line around 0.41 (prose 0.09-0.38
depending on layout model, hexameter 0.08), no preferred lengths (N_eff 17.6
vs 4.7 in hexameter), and no metrical specialization of the final word
(V = 0.08 by syllables, flat position profile, zero compensation). The one
strong line-position effect is morphological: line-final words have distinctive
endings (V = 0.34 on the last two characters), stronger than in hexameter, but
without the fixed metrical slot that defines verse finals. The honest summary
is: a decorated line end, not a measured line.

## Limitations

- The syllable proxy ignores elision, hiatus and stress; it underestimates the
  metrical count in verse, though it passed the pre-registered hexameter check.
- The prose control is modern printed Latin from Gutenberg, not a medieval
  manuscript; the ragged-right re-wrap is an attempt to model manuscript layout
  but is still a simulation.
- The pre-registration named Cicero, De Officiis as the second prose text; that
  Gutenberg edition is bilingual Latin-English, so Sallust was used instead.
  The substitution was made during data preparation, before meter statistics.
- Line breaks in a manuscript also reflect page width, drawings and paragraph
  ends; paragraph-final lines were excluded in a sensitivity check with the same
  result.
- GC (v101) could not be used with the EVA token rule; no verdict from it.
- The parallel project alxbouchard/voynich-research reached related negatives:
  S154 found a 187-character regularity over three-line groups on f76r, but
  only 2 of 1512 segmentations minimize the deviation, the effect depends on
  the transcription, and the rule fails elsewhere; S115 tried to read ten
  f84v lines as verses of equal length and got contradictory readings, with
  the 1478 copy control exposing method errors.

## Next test

Pre-register a line-final *ending class* test with a matched category budget:
compare the Voynich final-word ending distribution to (a) its own middle words,
(b) Latin prose and hexameter finals, using the same number of pooled
categories and a permutation null that preserves each language's ending
inventory. Also test whether the final word is predictable from the penultimate
word (cadence) and split by Currier A/B. If line-final morphology is a scribal
line-completion habit, it should be independent of line length; if it is a
cadence, it should interact with the syllables of the rest of the line.

## Abstract (French)

**B10 - Metre.** Question : les lignes du Voynich se comportent-elles comme des
vers ? Nous comparons ZL et IT a du latin en prose et en hexametres (Gutenberg),
avec un proxy syllabique (groupes de voyelles), pre-enregistre avant tout
resultat. Resultats : les lignes du Voynich ont un CV de syllabes par ligne de
0,41, contre 0,08 pour l'hexametre et 0,38 pour la prose disposee en lignes
irregulieres ; le nombre effectif de longueurs est de 17,6 contre 4,7 en vers ;
la contrainte sur le mot final par le nombre de syllabes est faible (V = 0,08,
profil de position plat), mais les deux dernieres lettres du mot final sont
fortement contraintes (V = 0,34). Verdict : pas de metre quantitatif ; la fin de
ligne est marquee morphologiquement, pas mesuree. Limites : proxy syllabique
approximatif, prose moderne, Cicero remplace par Salluste. Prochain test :
comparer les classes de finales avec un budget de categories apparie.

## Files

- PRE-REGISTRATION.md - thresholds and decision rules, written first.
- REPORT.md - this report.
- src/ivtff.py - IVTFF parser (adapted from wave2/b6-line-grammar).
- src/build_voynich.py - Voynich line extraction.
- src/build_latin.py - Gutenberg Latin extraction.
- src/lib.py - syllable proxy and statistics.
- src/analyze.py - pre-registered analysis.
- src/explore.py - post-hoc robustness checks.
- data/voynich_lines.json, data/latin_lines.json - derived line data.
- data/results.json, data/results_y.json, data/explore.json - all numbers.
- data/raw/ - downloaded Gutenberg texts.
