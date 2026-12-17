# PRE-REGISTRATION - Q38 stable sign (wave10)

Written 2026-12-16, before any computation on the Voynich manuscript in this
workstream. Instrument calibration was done only on Hebrew and synthetic
controls. The three Voynich transcriptions were hashed (below) but not
analysed. Once this file was hashed, no statistic definition, threshold or
interpretation band was allowed to change.

## Question

Q38 of the Codex open-questions register (docs/PISTES.md, "Après l'étude 125"):

> Quel signe se répète et conserve-t-il une même valeur sur des mots différents ?
> Un essai doit prévoir des contrôles en hébreu et des homophones.

Source report: alxbouchard/voynich-research, research/2026-12-15-profils-de-repetition/RAPPORT.md.
Its closing remark: the 2,1,1,1 profile of FCC89 forgets *which* sign repeats;
a fixed substitution forces the two C's to be two copies of the same letter, an
additional constraint the published statistic does not measure.

## Precise restatement (documented interpretation)

The question is under-specified, so it is restated as:

**P1.** For words in which exactly one distinct sign repeats, is the identity of
that repeated sign predictable from the rest of the word? A system in which each
sign keeps one value across words (a function sign -> letter, with or without
homophones) should make the repeated sign predictable, because the doubled
letter is constrained by the word's remaining letters (roots, patterns,
phonotactics). A system in which a sign's value changes with context
(polyphony) or with every occurrence (fresh permutation) should not.

**P2.** Is the repetition structure dominated by adjacent identical pairs
(doublets), and how concentrated is it on a few signs?

This interpretation follows the source's own words: "which sign repeats and does
it keep the same value on different words". It does not claim to test meaning.

## Data

Voynich (shared, read-only, /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/):

| file | edition | sha256 |
|---|---|---|
| ZL3b-n.txt | Zandbergen-Landini EVA- | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | Takahashi EVA-T | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| GC2a-n.txt | v101 | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |

Primary corpus: P0 (ordinary prose) loci, all tokens. Tokens containing '?'
are dropped; @NNN references are mapped to one private-use sign; EVA
characters are the signs (the same convention as the five-sign FCC89 example).
Secondary variants, pre-registered: all loci, and "depot units"
(cth ckh cph cfh ch sh iii ii eee ee grouped greedily).

Hebrew references (downloaded open sources, data/):
- Westminster Leningrad Codex (openscriptures/morphhb), Torah: Gen, Exod, Lev, Num, Deut.
- Kuzari (Sefaria API), five parts.
Word extraction keeps Hebrew letters only, splits on everything else, merges the
five final forms into their ordinary letters (22 letters, as in study 125's
alternate reading). Each source is subsampled to N = 33,976 words (ZL P0 token
count), seed 1, before any control is built.

Derived controls (identical treatment for Hebrew and, where applicable, Voynich):
- homophones k = 2 and 3: each letter written with k distinct signs, chosen i.i.d. per occurrence (seeds 10-12);
- positional homophones k = 2: one sign for word-initial position, one elsewhere (seeds 10-11);
- polyphony: letters merged in random pairs into 11 signs (seeds 10-11);
- per-word permutation: fresh alphabet permutation for each word (seeds 10-14);
- random text: same word lengths, signs drawn i.i.d. from the unigram distribution (seeds 10-11);
- Markov text: sign bigram and trigram models fitted on the same words, lengths kept (seeds 10-11).

## Statistics (fixed)

**P1 repeated-sign prediction skill.**
Cases: word tokens whose sign multiset has exactly one distinct sign with
count >= 2. Target: that sign. Rest: all other signs (two occurrences of the
target removed), as a sorted tuple.
Predictor: leave-one-out naive Bayes over word-internal co-occurrence,
score(candidate) = sum over rest signs t of log((cooc(candidate,t)+0.5)/(n(candidate)+0.5*K)),
K = number of candidate signs (those appearing as a target).
Accuracy = share of cases where the top score is the true target.
Base = share where the globally most frequent target is correct.
**Skill = accuracy - base**; normalised skill = (acc-base)/(1-base).

**P2 doublet share**: adjacent identical pairs / all repeat events (occurrences
beyond the first of a sign in a word).

**P3 top-5 share**: share of repeat events carried by the five most repeating signs.

**P4 2,1,1,1 census**: for word tokens with multiplicity profile exactly
(2,1,1,1), the repeated sign's frequency distribution (top five and their share).

## Instrument calibration on controls (already run, known material only)

Torah / Kuzari (34k words each), skill:
- plain: +0.130 / +0.125
- homophones k=2: +0.044..+0.069 / +0.060..+0.072
- homophones k=3: +0.034..+0.038 / +0.026..+0.047
- positional homophones: +0.174 / +0.282
- polyphony pairs: +0.067, -0.003 / +0.032, -0.043
- per-word permutation: -0.004..+0.003 / -0.004..+0.002
- random text: -0.094..-0.111 / -0.148..-0.160
- Markov bigram: -0.015..-0.006 / -0.059..-0.045
- Markov trigram: -0.033..-0.003 / -0.047..-0.043
- doublet share: 0.13 (language), 0.29-0.35 (polyphony), 0.44-0.50 (random)
- top-5 share: 0.80 (plain), 0.39-0.54 (homophones), 0.24 (permutation)

## Pre-registered predictions for controls

1. Plain Hebrew has a clearly positive skill (>= +0.05) on both sources.
2. Homophonic Hebrew stays positive but lower than plain Hebrew.
3. Positional homophones stay positive.
4. Polyphony gives a weak, possibly non-positive skill.
5. Per-word permutation gives skill within +/- 0.02.
6. Markov bigram/trigram give skill <= +0.02.
7. Random text gives a negative skill.
8. Doublet share is ~0.13 for language-like text and rises with polyphony/randomness.
9. Top-5 share is high (~0.8) for plain Hebrew and low (~0.25) under per-word permutation.

If any of 1-3 fails on the Hebrew controls, the test is declared invalid for
the Voynich and no conclusion is drawn from it.

## Pre-registered decision rules for the Voynich

Gate G1 (transcription consistency), on ZL P0, IT P0, GC P0:
- **IDENTITY-POSITIVE**: ZL skill >= +0.05, at least one of IT/GC >= +0.05, none <= 0.
- **IDENTITY-NEGATIVE**: ZL skill <= +0.02, or all three transcripts < +0.05.
- **MIXED**: otherwise.

Gate G2 (controls): a transcription's skill counts as "above controls" only if
it exceeds the maximum of its own per-word permutation and Markov 2/3 skills by
at least +0.03.

Interpretation bands (Hebrew-calibrated, applied to ZL P0 skill):
- >= +0.10: language-like identity consistency;
- +0.05..+0.10: homophone-like (identity present, diluted);
- +0.02..+0.05: weak;
- <= +0.02: no evidence of stable sign identity.

## What the test can and cannot establish

A positive result shows that the identity of a repeated sign is predictable
from the rest of its word beyond local n-gram structure. That is *necessary*
for signs to keep one value across words, and it is compatible with a real
language under a substitution (plain or homophonic). It is *not sufficient*: a
structured generator with consistent sign identities, or a copied-word
generator, could also pass. A negative result would count against every
stable-value regime tested here, including homophonic ones, since all of them
kept a positive skill on Hebrew.

## Secondary analyses (pre-registered, not gating)

- Currier A vs B strata on ZL P0 (labels from the ZL comments).
- All-loci reading and depot-unit reading of the three transcriptions.
- P2-P4 tables for every corpus.

## Reproducibility

Code: src/ivtff.py, src/corpora.py, src/q38.py, src/run_battery.py.
Control outputs: data/results_hebrew.json. Voynich outputs: data/results_voynich.json,
data/results_variants.json.
