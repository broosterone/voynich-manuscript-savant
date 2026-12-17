# Q33 - A rule that treats line ends and predicts elsewhere the reading of ambiguous signs

Workstream Q33, wave 17, Voynich assault, 2026-12-17. Folder: `wave17/q33/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any new statistic; Amendment 1
declares the exploratory rhyme test before it was run). No word is assigned a meaning
anywhere.

## Question

Open question Q33 (S130), from `docs/PISTES.md` (Après l'étude 130), resting on
`research/2026-12-15-lecture-orak/RAPPORT.md` of `alxbouchard/voynich-research`:

> **A rule that treats line ends and predicts elsewhere the reading of ambiguous
> signs is still needed; an internal rhyme and a last word are not a key.**

Study 130 tested the Turkic proposal that a word containing *orak* means July. Its
report states what would advance the reading: a **graphical rule fixed before seeing
new passages**, indicating **where to expect K** and **how to handle line ends**, and
**predicting grammatical forms in an independent passage** without choosing the sound
from the expected meaning. Q33 is thus not a property of the manuscript that one
statistic can settle; it asks for a *reading rule* with three obligations:

- **R1 (line ends)** - the rule must say what happens at line ends.
- **R2 (elsewhere)** - it must predict the reading of ambiguous signs away from line ends.
- **R3 (not a key)** - an internal rhyme or a single last word is not sufficient evidence.

No word of the manuscript has a verified meaning and no sign-value rule exists in this
project or in the source repository. This workstream therefore tested the
prerequisites any such rule must satisfy, and closes Q33 only if the data can decide it.

## Data

Shared read-only files in `tmp/voynich-2026-12-16/`:

| file | alphabet | P lines | lines n>=5 | paragraph spans | paragraph-final P lines |
|---|---|---|---|---|---|
| ZL3b-n.txt (md5 1b9c653b4194b6841cb2f010558de1c8) - **primary** | EVA- | 4,130 | 3,658 | 740 | 740 |
| IT2a-n.txt (md5 0e7b3a6a3053c7d35a52feed8ff103de) - **replication** | EVA-T | 4,118 | 3,639 | 772 | 772 |

Paragraph-type lines only (IVTFF meta `P`), parsed with the B6 IVTFF parser (copied
into `src/`; shared files never written). Clean token: `^[a-z]{1,20}$` after the
parser's normalisation. Paragraph spans are the `<%>` ... `<$>` pairs (B7 rule):
4,117 / 4,118 P lines fall inside a span (B7's 13 ZL outsiders reproduced). GC2a is
not EVA-comparable and is not used for token statistics.

## Method

Four confirmatory tests, fully specified in `PRE-REGISTRATION.md`:

- **C1** - line-end vs paragraph-end: 10 B6 suffix classes x {last of a
  non-paragraph-final line, middle} (Cramer V_excl), a dedicated `am`-vs-rest odds
  ratio in the same set (OR_am_excl), and an `am` OR for paragraph-final vs
  non-final line ends (OR_am_pf). Verdict rules: "line-end" if V_excl >= 0.15 and
  OR_am_excl >= 2.0; "paragraph-end" if OR_am_pf >= 2.0 and V_excl < 0.15.
- **C2** - type inventory: fraction f of line-final `am` tokens whose type also
  occurs at a non-last position, against a null that permutes `am` types among
  `am` positions (999 permutations, seed 20261217). "Distinct inventory" if
  f <= 0.80 and p <= 0.01.
- **C3** - truncation: length-stratified difference D between the rate at which
  last and middle words are proper prefixes of a longer corpus type, against a
  within-line shuffle (999 permutations). "Truncated" if D >= 0.05 and p <= 0.01.
- **C4** - ambiguity: ZL/IT token pairs aligned with difflib; character similarity
  of pairs touching the final token vs middle pairs; label permutation within
  lines (999 permutations). "Line-end ambiguity" if D4 <= -0.05 and p <= 0.01.
- **E1** (exploratory, Amendment 1) - internal rhyme: does the last word's suffix
  class (or its last two characters) recur earlier in the line, against a B6-style
  word shuffle; penultimate word as internal control.

ZL is primary; IT must agree in direction. Holm 0.05 over C2-C4; C1 is a
threshold-based classification fixed in advance.

## Results

### 0. Baseline replication (pipeline check, B6)

| corpus | V (10x5) | NMI | last-vs-middle V | mean length last / middle |
|---|---|---|---|---|
| ZL | **0.1127** (B6 0.1127) | **0.0117** (B6 0.0117) | 0.2276 (B6 0.228) | 4.69 / 4.95 |
| IT | **0.1214** (B6 0.1214) | **0.0134** (B6 0.0134) | 0.2489 (B6 0.249) | 4.64 / 5.06 |

The parser and the statistics reproduce B6 exactly. `am` sits in B6's `other` class;
473 of the 649 `am` tokens on n>=5 lines are line-final (72.9%), independently
reproducing B6's 473/649.

### 1. C1 - the line-end register is a line-end, not a paragraph-end, effect

| corpus | V_excl | OR_am_excl | OR_am_pf | verdict |
|---|---|---|---|---|
| ZL | **0.2440** | **29.74** | 0.442 | **line-end** |
| IT | **0.2639** | **28.93** | 0.515 | **line-end** |

Restricting to lines that are not paragraph-final leaves a register stronger than
the full B6 one (0.244 vs 0.228 last-vs-middle). Paragraph-final last words are, if
anything, *less* likely to end in `am` than other line-final words (OR 0.44 / 0.51).
So the `am` excess belongs to line ends, not to paragraph ends - the opposite of a
paragraph-end confound. The dedicated table (ZL): `am` 34 / 439 / 103 at
paragraph-final last / other last / middle vs rest 473 / 2,666 / 18,677.

### 2. C2 - the line-final `am` inventory is largely shared

| corpus | am tokens at last | f observed | null mean | p(low) | verdict |
|---|---|---|---|---|---|
| ZL | 496 | 0.617 | 0.670 | 0.018 | shared inventory (threshold not met) |
| IT | 497 | 0.618 | 0.677 | 0.007 | distinct inventory (threshold met) |

The direction is the same in both transcriptions - line-final `am` types are
slightly less likely to occur inside lines than a random redistribution of the same
`am` types would give - but the effect is small (about 0.05-0.06 below the null) and
crosses the pre-registered p <= 0.01 only in IT. Top types are the same on both
sides: line-final `am, dam, otam, qokam, okam, ram, cham, oram...`, interior
`dam, otam, am, okam, cham, ytam...`. Interpretation: about 62% of line-final `am`
tokens have a type that also occurs elsewhere, so this is mostly one vocabulary under
a positional skew, with at most a mild type specialisation that is not robust.

### 3. C3 - line-final words are not truncated forms

| corpus | D | null mean | p(upper) | verdict |
|---|---|---|---|---|
| ZL | **-0.162** | -0.002 | 1.000 | not truncated |
| IT | **-0.158** | -0.002 | 1.000 | not truncated |

At every length, line-final words are *less* often proper prefixes of longer corpus
types than middle words of the same length (ZL length 4: 0.548 vs 0.890; length 5:
0.509 vs 0.718; length 6: 0.190 vs 0.333). The line-final shortening seen in B6
(4.69 vs 4.95 letters) is therefore not abbreviation by truncation of an otherwise
longer word. A line-end convention based on simple truncation would predict the
opposite sign and is not supported.

### 4. C4 - line-final signs are only slightly less stable between transcriptions

| pairs | sim last | sim middle | exact last | exact middle | D4 | p(lower) | verdict |
|---|---|---|---|---|---|---|---|
| 4,028 last / 25,782 middle | 0.937 | 0.961 | 85.2% | 90.8% | **-0.024** | 0.001 | no line-end-specific ambiguity (below the -0.05 threshold) |

The last token differs slightly more often between ZL and IT than middle tokens
(exact match -5.6 points), and the difference is statistically detectable, but it is
less than half the pre-registered effect size. Mean (|IT| - |ZL|) is -0.002 at the
last token against +0.044 in middle positions: the transcriptions disagree about
mid-line length, not about line-final length. The two transcriptions do not show the
line end as a zone of dramatically higher sign ambiguity.

### 5. E1 (exploratory) - the "internal rhyme" is position-dependent, not evidence

| target | rhyme-1 observed / null mean | rhyme-2 observed / null mean |
|---|---|---|
| last word, ZL | 0.682 / 0.612 | 0.380 / 0.493 |
| penultimate, ZL | 0.646 / 0.569 | 0.539 / 0.454 |
| last word, IT | 0.682 / 0.606 | 0.375 / 0.496 |
| penultimate, IT | 0.645 / 0.563 | 0.544 / 0.456 |

The coarse suffix-class rhyme at the last word is above the shuffle null, but its
decomposition shows why: for the catch-all class `other` it is 0.416 vs 0.252, while
for specific classes it is 0.265 vs 0.360 - *below* chance. Exact two-character
rhyme at the last word is also below chance (0.380 vs 0.493). The penultimate word
shows the opposite pattern (specific-class rhyme 0.419 vs 0.327; exact rhyme 0.539 vs
0.454). The last word avoids repeating earlier endings; the penultimate attracts
them. An internal rhyme is thus a positional artefact: it is anti-rhyme exactly where
the line-end register is strongest.

## Verdict on Q33

**Q33 is not closed by the data.** By the source's own criterion a closure needs a
candidate rule that (a) was fixed before new passages, (b) says where to expect K,
(c) treats line ends, (d) predicts grammatical forms in an independent passage
without choosing the sound from the meaning. No such rule exists, and none can be
built from text statistics alone: the manuscript still has no sign value.

What the data now establish about the prerequisites:

1. **R1 is a genuine, non-trivial obligation.** The line-end register is real,
   replicates in IT, and is not a paragraph-end artefact (C1) nor packing mechanics
   (H1). It is not explained by truncation (C3), and line-final `am` is mostly the
   same vocabulary as interior `am` (C2). A rule must therefore specify a
   *position-conditioned reading of the same signs*, not a separate line-end
   alphabet or a simple abbreviation convention.
2. **R2 cannot even be posed yet.** Without sign values there is nothing to predict
   elsewhere. The only measurable prerequisite - whether line-final signs are more ambiguous between independent transcribers - gives a small effect below the pre-registered size (C4).
3. **R3 is confirmed.** The strongest line-final ending (`am`, OR ~30 vs middle) is
   exactly a last-word effect, and the internal rhyme is an anti-rhyme at that
   position (E1): neither is a key.

**Exactly what is missing:** a fixed sign-value hypothesis (in particular a
productive K rule stating where K is expected), an explicit line-end/abbreviation
convention declared before new passages, and an independent passage or aligned gloss
with known reading on which the rule's predictions can be checked without choosing
the sound from the meaning. The two public transcriptions cannot supply sign values;
they only bound how ambiguous signs are.

## Limitations

- Suffix classes are orthographic, not linguistic; `am` is a string ending, not a
  known morpheme.
- C2's null holds the `am` positions fixed; it tests type specialisation, not the
  overall positional excess (B6/H1 cover that).
- C3's prefix test detects truncation of a longer type, not other abbreviation
  devices (contraction, suspension marks, ligatures).
- C4 measures disagreement between two transcribers, not truth; a shared convention
  error is invisible. Pairs are only those difflib aligns, and lines shorter than 3
  tokens are excluded.
- Paragraph spans follow the `<%>`/`<$>` marks; 13 ZL P lines outside spans are
  excluded from C1.
- E1 is exploratory and post hoc by declaration; its decomposition was computed after
  seeing the primary rhyme result.
- One seed family (20261217); permutation p-values have resolution 1/1000.

## Reproduction

```bash
cd wave17/q33
python3 src/build_dataset.py     # shared IVTFF -> data/lines_{zl,it}.jsonl
python3 src/analyze.py           # C1-C4 + B6 replication -> data/results.json
cd src && python3 explore_rhyme.py && python3 explore_rhyme2.py   # E1 -> data/rhyme*.json
```

Files: `src/ivtff.py` (B6 parser, paragraph marks exposed), `src/build_dataset.py`,
`src/analyze.py`, `src/explore_rhyme.py`, `src/explore_rhyme2.py`;
`data/results.json`, `data/rhyme.json`, `data/rhyme_detail.json`.

## Résumé (français)

Q33 (S130) demande une règle qui traite les fins de ligne et prédit ailleurs la lecture
des signes ambigus. Quatre tests pré-enregistrés sur ZL et IT montrent que la fin de
ligne est un registre réel, non réductible à la fin de paragraphe (V = 0,244 hors
lignes finales de paragraphe ; OR de `am` = 29,7), et non expliqué par la troncature
des mots (à longueur égale, les mots de fin de ligne sont moins souvent des préfixes
que ceux du milieu). L'inventaire des types en `am` reste largement partagé avec
l'intérieur, et l'ambiguïté entre transcriptions n'est que légèrement plus forte à la
fin de ligne (D = -0,024, seuil -0,05). La « rime interne » est un effet de position :
anti-rime au dernier mot, rime au pénultième. Aucune valeur de signe n'existe : la
question ne peut pas être fermée ; il manque une hypothèse de lecture fixée d'avance,
une convention explicite de fin de ligne et un passage indépendant pour la vérifier.
