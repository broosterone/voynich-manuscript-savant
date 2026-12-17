# Q35 - Stroke grouping and the escape clauses of study 128

Workstream Q35, wave 18, Voynich assault, 2026-12-17.
Folder: `wave18/q35/`. Pre-registration: `PRE-REGISTRATION.md` (written before
any statistic below was computed). No word is assigned a meaning anywhere.

## Question

Q35 is entry Q35 of `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, from
`docs/PISTES.md` ("Après l'étude 128"):

> Les choix indépendants de graphies limitent fortement les signes secondaires
> dans les lectures étudiées. Un choix dicté par la valeur voisine, la position
> ou une convention d'abréviation échappe à cette preuve. Le regroupement des
> traits doit être justifié indépendamment.

i.e. study 128 constrains random homophonic replacement of signs, but (a) a
choice dictated by the neighbouring value, by position, or by an abbreviation
convention escapes the proof, and (b) the grouping of strokes into signs must be
justified independently. The map records our status as *partial*
(wave7/g1-position-dependence: position effects tested, stroke grouping not).

## Sources read

Codex repository `alxbouchard/voynich-research` (main, fetched 2026-12-17):
`docs/PISTES.md`; `research/2026-12-15-signes-au-choix/RAPPORT.md`,
`METHODS.md`, `PROTOCOLE.md`. Our project: `wave7/g1-position-dependence/REPORT.md`;
`wave4/c6-robustness/REPORT.md` and its `data/v101_equivalence_table.csv`.
Shared data: `ZL3b-n.txt` (EVA-), `IT2a-n.txt` (EVA-T).

## What study 128 proves, and what escapes it

Study 128 tests a fixed sign inventory in which a plaintext unit may be spelled
with several signs, chosen independently per occurrence with page-specific
probabilities. On Reddy & Knight's 43 B faces (17,496 groups, 34 signs), a key
with 22 values and at most two equiprobable signs per value would require at
least 26 values. Its own authors state: "La conclusion résiste à une remise en
ordre arbitraire des signes à l'intérieur de chaque mot. Elle dépend de l'unité
de transcription et du mécanisme de choix." The grouping used is
`cth ckh cph cfh ch sh iii ii eee ee` -> `T K P F C S J I R E`, greedy, and
"each reading hypothesizes that its units are atomic before any permutation".

## Data and conventions

Paragraph-type IVTFF lines only; tokens matching `^[a-z]{1,20}$` (the B6/G1
convention, other tokens dropped). ZL: 4,130 lines, 28,665 clean tokens; IT:
4,118 lines, 33,639 clean tokens. Composite occurrences (greedy, ZL/IT):
ch 8,852/10,136; sh 3,769/4,256; ii 3,548/4,054; ee 3,514/3,925;
ckh 788/881; cth 784/909; eee 311/360; cph 174/203; iii 142/163; cfh 55/69.

## T1 - Continuation profiles: where a split changes anything

For each first character X of a composite, over all clean tokens, the next
character distribution and H(next|X) in bits:

| X | corpus | n | H(next\|X) | main continuations |
|---|---|---:|---:|---|
| c | ZL | 10,655 | 0.914 | h .831, k .074, t .074, p .016, f .005 |
| c | IT | 12,316 | 0.974 | h .823, t .077, k .074, p .017, f .006 |
| i | ZL | 9,554 | 1.392 | n .529, i .401, r .054 |
| i | IT | 11,014 | 1.486 | n .518, i .398, r .058 |
| e | ZL | 16,100 | 2.545 | d .274, e .257, y .208, o .154 |
| e | IT | 18,102 | 2.570 | d .266, e .257, y .205, o .162 |
| s | ZL | 5,533 | 1.617 | h .681, END .139, a .082, o .052 |
| s | IT | 6,590 | 1.767 | h .646, END .151, a .085, o .058 |

A finer look at the c-family (pair count, then how often the pair is followed
by h) shows that some groupings are informationally forced: in ZL
`ct` -> `cth` 784/784, `cp` -> `cph` 174/174, `cf` -> `cfh` 55/55,
`ck` -> `ckh` 788/790; in IT 909/946, 203/206, 69/72, 881/905. Once `ct` is
written, nothing is chosen: "cth = ct + h" and "cth atomic" generate exactly the
same strings, so no statistic can separate them in ZL. The real competition is
between h and t/k/p/f after `c`, i.e. across the c-family, where the choice is
far from determined (.83 h).

## T2 - Position homogeneity (pre-registered test)

Among occurrences of X = g[0], the 2 x 3 table (next char is g[-1]: yes/no) x
(position of X: initial / medial / final), G statistic, p from 10,000 label
permutations. Because ch, cth, ckh, cph, cfh share X=c and g[-1]=h, and
ii/iii share X=i, g[-1]=i, and ee/eee share X=e, the ten entries collapse to
four distinct tests; p is identical within a family.

| test | corpus | G | p | continuation share init/med/final |
|---|---|---:|---:|---|
| c-family (ch, cth, ckh, cph, cfh) | ZL | 137.34 | < 1e-4 | .872 / .787 / - |
| c-family | IT | 122.15 | < 1e-4 | .860 / .785 / - |
| sh | ZL | 1640.75 | < 1e-4 | .750 / .813 / .000 |
| sh | IT | 1931.80 | < 1e-4 | .730 / .756 / .000 |
| ee, eee | ZL | 60.75 | < 1e-4 | .554 / .257 / .000 |
| ee, eee | IT | 74.31 | < 1e-4 | .510 / .257 / .000 |
| ii, iii | ZL | 8.78 | .021 | (cells tiny: 2/2 init, 3831/9547 med, 0/5 fin) |
| ii, iii | IT | 6.10 | .085 | (8/13 init, 6618/10995 med, 6/6 fin) |

At the pre-registered Bonferroni threshold (family alpha .01 over ten entries,
per-test .001): the c-family, sh and ee/eee are POSITION-DEPENDENT; ii/iii show
NO POSITION EFFECT (p > .001; for ii/iii the final-position cells have
n <= 6 and decide almost nothing). Positions in this table are pooled over all composites of a
family, so the c-family result says: the choice between h and t/k/p/f after c
depends on where c sits - exactly the "choice dictated by position" escape
clause, now measured rather than assumed.

## T3 - Grouped versus split model selection

Segmentation A = the greedy grouping; segmentation B_g = the same list without
g. Unit unigram model with add-0.5 smoothing, page-parity cross-validation
(train on one parity, score the other, both directions). Delta = log2 P/word
(split) - log2 P/word (grouped): **negative means the grouped segmentation
predicts held-out words better**. Pre-registered thresholds (+-0.01 bits/word)
kept; see the deviation note on the sign.

| composite | ZL Delta | IT Delta | verdict |
|---|---:|---:|---|
| ch | -1.648 | -1.547 | GROUPED |
| sh | -0.685 | -0.617 | GROUPED |
| cth | -0.368 | -0.329 | GROUPED |
| ckh | -0.347 | -0.299 | GROUPED |
| ii | -0.330 | -0.316 | GROUPED |
| cph | -0.106 | -0.086 | GROUPED |
| ee | -0.042 | -0.043 | GROUPED |
| cfh | -0.040 | -0.032 | GROUPED |
| eee | +0.012 | +0.012 | SPLIT (marginal) |
| iii | +0.001 | +0.002 | TIE |
| control (o,k) | -0.257 | -0.213 | GROUPED (unexpected) |
| control (q,o) | -0.462 | -0.417 | GROUPED (expected) |
| control (a,i) | -0.105 | -0.105 | GROUPED |

The decisive line is the control: **merging `o`+`k`, two signs that are
certainly not one unit, is preferred by the same criterion** (and so is q+o,
which is at least a dependent digraph: P(o|q) = .980). The criterion therefore
has no specificity: "GROUPED" cannot be read as evidence of a stroke unit. Its
uniform verdict in favour of merging is the expected behaviour of a unigram
model, which prefers the coarser alphabet whenever the coarser units are
sufficiently predictable. The only composites where splitting wins are eee
(marginal) and iii (tie) - precisely those whose continuation is least
predictable (H(next|e) = 2.55).

## T4 - Cross-convention witnesses (documented only)

From C6's learned v101-EVA correspondence (54 entries; the table is a
dominant-correspondence summary, not a published v101 key) and from study 128's
own Reddy example:

| EVA composite | v101 witness (C6 table) | Reddy & Knight (study 128 RAPPORT) |
|---|---|---|
| ch | single glyph `1` (3,614 aligned, 99.8%) | single `S` (`BSC8AE` = `pchedal`) |
| cth | `K` (362, 100%) | - |
| ckh | `H` (306, 100%) | - |
| sh | `2` (1,077), `3`, `5`, `%`, `+`, `#`, `!` - seven distinct glyphs | - |
| cph / cfh | `G`,`J` / `U`,`r`,`F` (rare) | - |
| ii | none alone; `iin` -> `m` (1,635, 99.5%) | - |
| ee | none; `C` covers e (and sometimes ee) | two signs `CC` (`4OFCC8AR` = `qokeedar`) |
| iii, eee | none | - |

This is the only "independent justification" the record offers, and it is
weak: v101 corroborates ch/cth/ckh as single glyphs but splits sh into seven
glyphs (finer than EVA), has no witness for ii/ee/iii/eee, and its lineage
relative to EVA is undocumented - it is a different convention, not a
demonstrably independent observation of the strokes. Reddy agrees on ch and
disagrees with a unit ee. No convention in hand witnesses the full grouping.

## T5 - Sensitivity of the 128 conclusion to grouping

From study 128's own table (equal-choice model, at most two signs per value):
Reddy B 43 faces: grouped 26; IT grouped P0: 26; ZL grouped P0: 28; IT
character-by-character P0: 20; ZL character-by-character P0: **22**. The
headline "22 values with at most two equiprobable signs per value fails" is
established on Reddy (26) and survives grouping there; on ZL the ungrouped
reading needs exactly 22, the excluded number. Their conclusion is thus
grouping-dependent in exactly the way Q35 says, and they say so themselves.

## Verdict

**Q35 cannot be closed positively from text alone; the text-only part closes
negatively.**

- (a) Escape clauses. *Position*: established as real - the realization of the
  c-family, sh and ee/eee depends on position (p < 1e-4), ii/iii does not.
  *Neighbouring value* and *abbreviation convention*: not decidable from text
  alone, because both presuppose a reading (what a sign is worth, what a word
  abbreviates); no word has a verified meaning. This is not a lack of data but
  a lack of a key.
- (b) Stroke grouping. No text-only statistic can justify it independently:
  (i) for composites whose continuation is forced (`ct`->h 100% in ZL, cp, cf),
  atomic and split representations generate identical strings - observational
  equivalence; (ii) model selection over segmentations is not specific (the
  `ok` control is "GROUPED"); (iii) the available cross-convention witness
  (v101) is neither complete nor demonstrably independent.

What is missing, and what would close it: (1) stroke-level palaeography on the
parchment (Yale IIIF images), which decides what a stroke is; (2) a
provenance-documented transcription independent of EVA; (3) a validated key,
which would turn "value" and "abbreviation" from untestable clauses into
testable ones. Until one of these exists, further text-only work can only add
model-relative preferences, not identification.

## Deviations from the pre-registration, controls and negatives

- T3 sign: the pre-registration wrote Delta = loss(B)-loss(A) with "positive
  favours grouped"; the code stores Delta' = log2P(B)-log2P(A) = -Delta.
  Thresholds (+-0.01 bits/word) are unchanged; the table uses Delta' and the
  verdicts are read with the sign fixed above.
- The (o,k) control was expected SPLIT and came out GROUPED - reported as a
  failed negative control; it is the main reason the grouping part of Q35 is
  closed negatively rather than positively.
- (q,o): expected GROUPED and is GROUPED (P(o|q) = .980); it demonstrates the
  expected non-specificity.
- T2: ten composites correspond to four distinct tests; the Bonferroni rule
  was kept as pre-registered (conservative).
- Negative: no position effect for ii/iii; no cross-validation advantage of
  the grouping for eee/iii.

## Limitations

- Two EVA-family transcriptions (ZL, IT), one diffusion of the Reddy/v101
  results via documented summaries; no fresh Reddy alignment.
- Unigram model only; a bigram or context model could shift individual T3
  verdicts, but cannot remove the identifiability argument of the Verdict.
- Position classes are coarse (three classes) and pooled across a composite
  family.
- The v101 correspondence (C6) was learned from the same parallel text; it is
  a convention, not an independent stroke observation.
- No meaning is assumed anywhere; "unit" is a statement about segmentation,
  never about a letter.

## Reproduction

```bash
cd wave18/q35
python3 src/analyze.py    # data/results.json (T1, T2, T3; about 1 minute)
```

## Résumé (français)

L'étude 128 de alxbouchard/voynich-research borne fortement le remplacement
aléatoire de signes par une même lettre, mais son résultat dépend du
regroupement des traits et laisse échapper les choix dictés par la position, la
valeur voisine ou une abréviation. Nous montrons ici que (1) la position
influence réellement la réalisation des groupes cth/ch/ckh/cph/cfh, sh et ee/eee
(p < 10^-4) mais pas de ii/iii ; (2) aucun critère purement textuel ne peut
justifier le regroupement de façon indépendante - pour certains groupes
(ct -> cth à 100 % dans ZL) les représentations atomique et découpée engendrent
exactement les mêmes chaînes, et la sélection de modèle préfère même fusionner
o+k, qui n'est certainement pas une unité ; (3) le seul témoin d'une autre
convention disponible (v101) appuie ch/cth/ckh comme glyphes uniques mais découpe
sh en sept glyphes, sans témoin pour ii/ee/iii/eee, et son indépendance n'est pas
documentée. La question reste ouverte : il manque une paléographie des traits
sur les images, une transcription indépendante documentée ou une clé validée.
