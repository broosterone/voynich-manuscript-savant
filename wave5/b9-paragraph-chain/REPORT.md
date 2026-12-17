# B9 paragraph chaining: does a paragraph's initial word depend on the previous paragraph's final word?

Workstream B9 of the Voynich assault, 2026-12-16. Folder: `wave5/b9-paragraph-chain/`.
Pre-registration: `PRE-REGISTRATION.md` plus Amendment 1, written before any
pair-level dependence statistic was computed. No word is assigned a meaning
anywhere.

## Question

B7 established that paragraph-initial and paragraph-final positions are
distinct word slots and proposed as its next test whether the initial word of
a paragraph depends on the final word of the preceding paragraph ("paragraph
chaining"). A text with discourse structure should show such a dependence; a
generator without long-range structure should not. Secondary questions: the
same dependence for first-to-first and last-to-last paragraph pairs, and the
size of any chain effect compared with ordinary within-paragraph dependence
(initial-to-final of the same paragraph, line-boundary pairs, adjacent words).

## Data

| corpus | paragraphs | pages | chain pairs | words/tokens | source |
|---|---|---|---|---|---|
| ZL3b-n (EVA-) | 740 | 207 | 533 | 34,767 | B7 `paragraphs_zl.jsonl` |
| IT2a-n (EVA-T) | 772 | 206 | 566 | 34,411 | B7 `paragraphs_it.jsonl` |
| Caesar, *De Bello Gallico* I-VIII | 459 | - | 457 | 51,105 | B7 Gutenberg texts |
| Augustine, *Confessiones* | 1,105 | - | 1,104 | 120,994 | B7 Gutenberg text |
| TIMM generator on the ZL skeleton | 740 | 207 | 533 | 34,767 | C4 `corpora_full.json` |

A chain pair is two consecutive paragraphs on the same page in line order;
u = last clean word of the first, v = first clean word of the second. 159 ZL
pages have at least two paragraphs; 495 of the 533 pairs are line-adjacent
(CHAIN_ADJ). The Latin works are single sequences; a pseudo-page variant cuts
them into blocks with ZL's page sizes (reported only as a control). The TIMM
text (Timm/Schinner self-citation generator) is cut into exactly the ZL page,
paragraph and line structure.

## Method

Pre-registered in `PRE-REGISTRATION.md`: statistics M_letter
(MI between last letter of u and first letter of v, primary), M_first, OR_G
(gallows odds ratio), M_type (word-level MI), dLL (cross-validated backoff
bigram gain over the marginal, bits/pair), EQ, R2; permutation nulls that
shuffle paragraph order within pages (Null W) or across the section (Null S);
B = 1000, seed 20261216; a five-test confirmatory family (M_letter, M_first,
OR_G, M_type, dLL on CHAIN) with Holm at 0.05; a positive claim requires
Holm-significance, an NMI excess >= 0.02 and IT replication. All MI values are
plug-in estimates in bits; their bias is calibrated by the permutation null and
only excesses over the null are interpreted. The same machinery is applied to
the Latin and generator controls.

## Results

### 1. The paragraph chain shows no dependence

CHAIN pairs, ZL (N = 533), Null W:

| statistic | observed | null mean | null 95th pct | excess | NMI excess | p |
|---|---|---|---|---|---|---|
| **M_letter** | 0.1375 | 0.1250 | 0.1499 | +0.0125 | +0.0047 | **0.230** |
| M_first | 0.1491 | 0.1576 | 0.1837 | -0.0085 | - | 0.679 |
| OR_G (two-sided) | 1.345 | 1.388 | 2.823 | -0.043 | - | 0.629 |
| M_type | 7.769 | 7.813 | 7.884 | -0.0435 | - | 0.841 |
| dLL | -0.313 | -0.287 | -0.247 | -0.0262 | - | 0.875 |
| EQ | 0.000 | 0.0003 | 0.0019 | -0.0003 | - | 1.000 |
| R2 | 0 | 0.62 | 2 | -0.62 | - | 1.000 |

The smallest p in the confirmatory family is 0.230, so no test is significant
after Holm (all adjusted p = 1.0). The pre-registered NMI effect threshold
(0.02) is missed by a factor of four. No exact final-to-initial word repetition
occurs (EQ = 0; the null expects 0.14 on average) and no pair type repeats
(R2 = 0 vs 0.62).

- Section-level shuffle (Null S): ZL observed 0.1113 vs null 0.1106
  [95th pct 0.1382], p = 0.464.
- Line-adjacent chain only (CHAIN_ADJ): excess +0.0045 bits, NMI excess
  +0.0020, p = 0.379.

### 2. IT replication

IT CHAIN (N = 566): M_letter 0.1142 vs null 0.1161 [0.1400], excess -0.0019,
NMI excess -0.0011, p = 0.544; M_first p = 0.440; OR_G 2.113 vs 1.160
[2.551], p = 0.126; M_type p = 0.987; dLL p = 0.998. Null S p = 0.645. Nothing
replicates, nothing is nominally significant.

### 3. First-to-first and last-to-last

M_letter between consecutive paragraph initials (FF): ZL +0.0085 bits,
p = 0.276; IT +0.0041, p = 0.370. Between consecutive paragraph finals (LL):
ZL -0.0062, p = 0.638; IT +0.0074, p = 0.282. Neither direction chains.

### 4. Effect size against within-paragraph dependence

Same statistic (M_letter), same sample size (N = 533 pairs, 200 subsamples,
exchange null within page), NMI excess:

| pair set | ZL | IT | detection rate at p <= 0.05 (ZL) |
|---|---|---|---|
| CHAIN (between paragraphs) | +0.0003 | -0.0024 | 0.00 |
| WI (initial vs final, same paragraph) | +0.0089 | +0.0036 | 0.32 |
| LINE (line boundary, same paragraph) | -0.0003 | -0.0001 | 0.04 |
| ADJ (adjacent words) | +0.0596 | +0.0557 | 1.00 |

At full N the picture is the same: WI +0.0244 bits (p = 0.037, not confirmed:
IT p = 0.220), LINE -0.0026 (p = 0.766), ADJ +0.1668 (p = 0.001, NMI excess
0.0672). Chaining is about 30 times weaker than within-paragraph
initial-to-final dependence and about 200 times weaker than adjacent-word
dependence; line boundaries show no dependence either. The only within-paragraph
dependence that is clearly present is local word-to-word.

### 5. Latin control: the test does detect chaining in real prose

Caesar (N = 457): CHAIN M_letter 0.2536 vs null 0.2180 [0.2537], excess
+0.0356 bits, NMI excess 0.0200, p = 0.052 (CHAIN_ADJ p = 0.041); LINE
+0.0271 (p = 0.001), ADJ +0.0349 (p = 0.001). Augustine (N = 1,104): CHAIN
+0.0183 bits, NMI excess 0.0050, p = 0.114; FF p = 0.023; LL +0.1106
(p = 0.001); LINE and ADJ p = 0.001. At the matched N = 533 the Caesar chain
has NMI excess 0.0206 with 68% detection, the Augustine chain 0.0063 with 22%.
Real Latin prose at this sample size produces the chain effect that is absent
in the Voynich.

### 6. Generator control

The TIMM self-citation text on the ZL skeleton has CHAIN M_letter 0.3963 vs
null 0.3424 [0.3849], excess +0.0539 bits, NMI excess 0.0148, p = 0.016
(LINE p = 0.086, ADJ p = 0.001, WI p = 0.944). A known generator does produce
detectable final-to-initial dependence across paragraph boundaries, stronger
than the Voynich's.

### 7. Power check

Copy mechanism (successor copies predecessor with probability q): detection
rate at p <= 0.05 is 0.07 (q = 0.05), 0.04 (q = 0.10), 0.10 (q = 0.20). The
letter-level test has little power against copying; it is sensitive only to
stronger dependence, which the Latin control shows it can reach (NMI excess
~0.02). The ZL null 95th percentile corresponds to an NMI excess of 0.0108:
an effect of that size sits at the edge of detection.

### 8. Sections and Currier languages (descriptive)

CHAIN M_letter excess (Null W): text-only +0.0297 (N = 292, p = 0.117),
herbal +0.0147 (119, 0.388), biological +0.1098 (67, 0.015), astronomical
-0.0089 (24, 0.532), pharmaceutical +0.1234 (25, 0.257), other (6, not
reported). Currier A +0.0465 (p = 0.182), B +0.0153 (p = 0.199). No group
survives correction; with the number of groups tested none of these is a
claim.

## Interpretation

Paragraph chaining does not exist in the Voynich text at any level we can
measure: final-to-initial, first-to-first and last-to-last all sit at their
permutation nulls, in both transcriptions, under both the within-page and the
section-level null. The effect size is NMI excess 0.0047 (0.0125 bits), well
below the pre-registered 0.02 threshold, while the same test detects chaining
in Caesar's Latin prose (0.0206, 68% detection at matched N), in Augustine
(0.0063) and in the TIMM generator (0.0148). Within the Voynich, dependence is
strong only between adjacent words and does not even cross line boundaries.
The paragraph boundary thus behaves as a positional slot (B7) rather than as a
discourse link. No meaning is implied.

## Limitations

- 533 chain pairs is small; type-level MI is dominated by plug-in bias (NMI of
  the raw estimate ~0.94) and only excesses over the null are interpretable.
- The power check shows the test would miss weak chaining (a 20% copy mechanism
  is detected 10% of the time); the negative is bounded, not absolute, at
  roughly NMI excess 0.01-0.02.
- Paragraphs are transcriber decisions (ZL vs IT differ by 32); circular pages
  (f67r2, f49v) have uncertain reading order, covered by CHAIN_ADJ.
- The Latin control is edited classical prose with typographic line breaks, not
  a medieval manuscript; its paragraphs are not the same discourse unit as a
  Voynich paragraph.
- Only forward chaining of adjacent paragraphs on the same page was tested.
- One manuscript, one text: no independent Voynich-like corpus exists.

## Next test

Raise the power at the class level instead of the letter level: reduce the
words to the positional classes already established by B5/B6 (gallows,
q-/ch-/sh-/y- onset, -aiin/-y/-dy endings) and estimate chain MI on those
classes, where the number of states is small enough for 533 pairs. Also test
whether a page's first paragraph differs from its later ones (the page-opening
slot is always a block start in B7's null), and run the same chain test on
other generators and on the Naibbe verbose-cipher control: the TIMM generator
chains, the Voynich does not, and a cipher control would show whether that
difference is informative.

## Reproduction

```
cd wave5/b9-paragraph-chain
python3 src/run_voynich.py     # data/voynich_results.json (ZL + IT)
python3 src/run_controls.py    # data/controls_results.json (Latin + TIMM)
python3 src/power_check.py     # data/power_check.json
python3 src/matched.py         # data/matched_comparison.json
python3 src/make_tables.py     # data/main_results.csv
```

Inputs are read-only files of `wave4/b7-paragraphs/data/` and
`wave3/c4-battery/data/`; the md5 sums are listed in `PRE-REGISTRATION.md`.
`src/recon*.py` are the structural checks made before the pre-registration;
`src/show*.py` print the tables above from the saved JSON.
