# Q12 - Can the scribe's reserved space be predicted from the line above?

Workstream Q12, wave 16, Voynich assault, 2026-12-16. Folder: `wave16/q12/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any alignment statistic was
computed). No word is assigned a meaning anywhere in this workstream.

## Résumé (français)

**Question.** Dans le corps d'un paragraphe, peut-on prédire où le scribe s'est ménagé
une place à partir des intervalles exacts de la ligne du dessus ? **Source.**
`alxbouchard/voynich-research`, `docs/PISTES.md` après l'étude 151, à la suite d'une
observation de Zandbergen en 78v.26 (le `f` haut de `fchedy` s'insère entre deux mots de
la ligne 25) ; l'étude 152 `entre-les-lignes` a tenté ce test et s'est arrêtée à son
contrôle de sensibilité. **Données.** Transcription ZL 3b et carte des glyphes de Ryan
Allen (22 novembre 2026, SHA-256 vérifié), qui donne les boîtes d'encre exactes de chaque
lettre. **Méthode.** 7 615 lettres hautes `k/t/p/f` sur 191 pages : présence de blanc au
droit de la lettre dans la ligne du dessus moins celle du dessous, avec ligne de base
locale, agrégée par page et testée par renversements de signe ; puissance calibrée par
injection d'un mécanisme de décalage de lignes entières. **Résultats.** Z = 0,049
(p bilatéral = 0,963) ; présence de blanc 0,144 au-dessus et 0,142 en dessous, contre
0,152 et 0,150 attendus au hasard ; puissance 0,876 pour un mécanisme agissant sur 10 %
des lignes, 1,000 à 25 %. **Conclusion.** Aucun alignement, alors que l'exemple isolé de
78v.26 est réel mais dans la queue de la distribution (5,6 % des sites). La question est
fermée négativement pour ce mécanisme.

## Question

Q12 of the open-questions map: "S151: can the place where the scribe left space inside a
paragraph be predicted from the exact intervals of the line above?" (`docs/PISTES.md`,
"Après l'étude 151", repo state open; our earlier status partial via wave 8 H1.)

The chain of sources is:

1. **Study 151** (`research/2026-12-15-empreintes-en-miroir/`) tried to identify which
   facing page a paint imprint came from. It succeeds on its two development openings
   and fails on its three reserved directions, so it stops before applying the method
   to the bath quire.
2. The PISTES entry then quotes **René Zandbergen's notice on f78v**
   (voynich.nu/q13): "There is one character in line 26 that intrudes between two words
   of line 25 above. It is unclear if this is the result of specific planning. This
   character usually only appears in top lines of paragraphs." In ZL, the character is
   the `f` of `fchedy` (line 26), between `sheckhedy` and `or` (line 25).
3. **Study 152** (`research/2026-12-15-entre-les-lignes/`) is the attempt to test it:
   do tall letters line up with the small blanks between groups of the line above more
   than with those of the line below? Its calibration detected only **663/1 000**
   simulated mechanisms when **800** were required, so the statistical comparison on
   the original positions was never launched.

Q12 asks, in short, whether the scribe's spacing is coupled to the line above, i.e.
whether the exact intervals of one line predict where space was left in the next.

Our own related waves: **wave8 H1** showed that line-filling (packing) mechanics does
not reproduce the line-final register, the within-line boundary MI or the position NMI;
it tests line-level statistics, not individual gaps. **wave2 B6** established the
line-position grammar that such mechanics would have to produce.

## Data

- `ZL3b-n.txt` (ZL 3b, EVA-, CC0): line identity, text type `P`, paragraph markers.
- `IT2a-n.txt`: consulted only for the motivating case (see Limitations).
- **Ryan Allen glyph map**, snapshot 2026-11-22 (`glyph-map.zip`, SHA-256
  `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`, verified on
  download; CC BY 4.0, credit "Ryan Allen, Voynich glyph map, ryanallen.com/voynich").
  `words.tsv` and `letters.tsv` give every word's and every letter's ink box in
  pixels of the Yale full-size JPEG.
- Eligible sites (design inputs, before any statistic): 15,974 single tall letters
  (`k` 8,847, `t` 5,544, `p` 1,259, `f` 324) in the map; 14,034 on prose continuation
  lines; 13,380 with prose neighbours; **7,615 with both neighbouring lines
  documented** at the letter (191 pages; Currier A 1,943, B 5,602, unassigned 70).
  Trust of the 7,615: auto-placed 5,012, auto-checked 1,789, auto 674, owner-traced 90,
  owner-answered 50. Study 152 had 831 tall sites.

## Method

Full definitions and thresholds are in `PRE-REGISTRATION.md`; summary:

- **Documented run** of a neighbour line at x: consecutive ZL words (no missing box)
  whose gaps are all <= 77 px (wider = interruption, drawing or margin) and which span
  [x-55, x+55] on the same photograph.
- **Blank presence** B(x): fraction of [x-10, x+10] covered by inter-word blanks.
- **Precision** P(x) = B(x) - [B(x-45) + B(x+45)]/2, a local baseline that removes the
  trivial fact that lines with short words have more blanks everywhere.
- **Site contrast** D = P(line above) - P(line below) for one tall letter.
- **Primary statistic**: page sums S_p of D, T = sum S_p, Z = T / sqrt(sum S_p^2),
  two-sided p by 9,999 whole-page sign flips (seed 20261216).
- **Decision rule**: ALIGNED if p <= 0.01 with a stable sign (leave-one-page-out, A/B
  agreement); NO ALIGNMENT if p > 0.05 and power >= 0.80 for a mechanism acting on
  25% of lines; INCONCLUSIVE otherwise.
- **Power calibration**: whole lines shifted by delta in {-36,...,36} px, with
  probability r choosing the delta that maximises mean P above, otherwise a random
  delta; 1,000 simulations per rate.

## Results

Code: `src/q12lib.py`, `src/count_sites.py`, `src/analyze.py`, `src/calibrate.py`,
`src/secondary.py`; numbers in `data/results.json`, `data/calibration.json`,
`data/secondary.json`.

### 1. The motivating case is real and reproduced exactly

78v.25: `sheckhedy` ink ends at x = 2254, `or` starts at 2308 (54-px blank). 78v.26:
the `f` of `fchedy` has box [2228, 2298], centre **2263.0** - exactly the published
value. Its blank presence is 0.95 above and 0.00 below (D = +1.20). It ranks 424th of
7,615 sites by |D| (top 5.6%): a genuine tail case, not a typical one.

### 2. Primary test: no alignment

| quantity | value |
|---|---|
| sites / pages | 7,615 / 191 |
| T = sum of page sums | 2.2375 |
| Z | **0.049** |
| p two-sided (9,999 flips) | **0.9633** |
| p one-sided (above) | 0.4842 |
| mean D per site | 0.00029 |
| leave-one-page-out Z range | -0.191 to 0.299 (sign not stable) |
| page sums positive / negative | 89 / 101 (one page exactly 0) |
| Currier A / B group Z | +1.169 / -0.778 (opposite signs) |

The observed Z is at the centre of the null distribution (calibration r = 0 gives mean
Z = -0.114, sd 0.947).

### 3. Absolute blank rates: chance level on both sides

| | at the tall letter | local baseline (x +- 45) |
|---|---|---|
| above | 0.1436 | 0.1519 |
| below | 0.1418 | 0.1503 |

8.90% of sites have a clear blank above (>= 0.8), 8.82% below; 20.1% have above > below.
Tall letters sit over blanks very slightly *less* often than chance on both sides, so
there is no symmetric alignment hidden by the above-minus-below cancellation.

### 4. Secondary and robustness analyses

| analysis | n | Z | p two-sided |
|---|---|---|---|
| all word starts (not only tall letters) | 12,940 | 0.216 | 0.84 |
| tall sites, repeated word in a neighbour excluded | 6,979 | -0.155 | 0.873 |
| tall sites, trust `auto` excluded | 6,941 | -0.209 | 0.830 |
| tall sites, owner-traced/answered only | 140 | 1.096 | 0.287 |
| distance d = 2 (L-2 vs L+2) | 4,820 | 0.877 | 0.394 |
| distance d = 3 (L-3 vs L+3) | 4,391 | -1.179 | 0.254 |

No local peak at d = 1: the d = 1 value (0.049) is not larger than d = 2 or 3, which is
what genuine line-to-line registration would predict.

**Descenders** (descriptive): when a descender (`y p q`) of the above line overlaps the
band, mean D = -0.073 (n = 1,214) against +0.014 without (n = 6,401); a descender below
gives +0.036 (n = 1,375) against -0.008 (n = 6,240). The two shifts are symmetric and
cancel: they are the geometric fact that descender ink reduces blank presence on its
own side, not a net preference.

**Gap-to-gap** (descriptive): mean distance from a blank centre to the nearest blank
centre is 139.9 px above and 152.5 px below (difference -12.5 px). But the difference is
-10.5 px at d = 2 and -5.4 px at d = 3: a smooth page-level gradient (lines get shorter
towards the paragraph end), not evidence of a special relation with the line above.

### 5. Power calibration

Injected mechanism (whole-line shifts), 1,000 simulations per rate, 199 flips:

| r (fraction of lines optimised) | power (alpha = 0.01) | reject at 0.05 | mean Z | sd Z | mean D |
|---|---|---|---|---|---|
| 0 | 0.006 | 0.041 | -0.114 | 0.947 | -0.0008 |
| 0.05 | 0.197 | 0.430 | 1.804 | 0.885 | 0.0128 |
| 0.10 | 0.876 | 0.967 | 3.485 | 0.726 | 0.0267 |
| 0.25 | **1.000** | 1.000 | 6.444 | 0.418 | 0.0689 |
| 0.50 | 1.000 | 1.000 | 7.939 | 0.221 | 0.1386 |

The r = 0 row is uniform (0.6% rejections at alpha = 0.01). Minimum detectable rate at
80% power: ~0.09 by interpolation, 0.10 verified (0.876). The pre-registered gate
(power >= 0.80 at r = 0.25) is passed with power 1.000. The observed mean D (0.0003) is
230 times smaller than the r = 0.25 mechanism's (0.0689).

*Deviation from the pre-registration*: the calibration used 199 sign flips per
simulation instead of 1,000 (p resolution 0.005, sufficient at the 0.01 threshold) and
five rates instead of three; the pre-registered rates 0, 0.25 and 0.5 are included and
the extra rates only refine the minimum detectable effect.

### 6. Decision

Per the pre-registered rule: **NO ALIGNMENT**. p = 0.963 > 0.05 and power at r = 0.25
is 1.000 >= 0.80. Q12 is closed negatively for this mechanism: a scribe who shifted
even ~10% of lines to fit tall letters under the blanks above would have been detected
with 88% power, and no such alignment exists in 7,615 sites.

## Limitations

- **Boxes are automatic**: only 140 of 7,615 sites are human-verified; most boxes are
  AI-placed ink boxes. Segmentation errors add noise (reducing power, not creating
  false positives), and the owner-only subset (Z = 1.10, n = 140) is too small to
  decide anything by itself.
- **The unit is the tall letter** because that is the mechanism's prediction. A scribe
  might reserve space for whole words or for descenders instead; the all-word test
  (Z = 0.216) also finds nothing.
- **Intent is not measurable**: a positive result would only have shown horizontal
  registration, not planning; a negative result cannot exclude a single deliberate
  placement such as 78v.26.
- **Descender avoidance is geometrically confounded** with blank alignment (both put
  tall letters over above blanks). The split above shows no net asymmetry, but the two
  mechanisms cannot be fully separated with this statistic.
- **ZL and IT disagree at the motivating case**: IT keeps an ordinary separation at
  78v.26. The example is therefore transcription-dependent even though its geometry is
  exact in ZL.
- Lines assembled from several photographs are excluded; coordinates are per photo.
- No reading, meaning or decipherment is involved.

## What is missing and would be needed

The exact intervals are not in the text transcription: they exist only in ink geometry
(from the glyph map or from image segmentation). For the specific question - does the
scribe's spacing respond to the line above - the text-level data now give a high-power
negative for planned tall-letter registration. What no text-based method can recover:
the scribe's intention and its chronology (whether he looked at the line above before
writing), a per-glyph human-verified segmentation at scale, or the physical pen path.
Those would need a palaeographic examination of the scans or the manuscript, not a
further statistical treatment of the transcription. The mirror-contact part of study
151 (physical imprints) is a separate, material question and is not decided here.

## Next test

If the question is pursued further, the informative next step is a 2-D collision model
using the per-letter y extents (ascender of L against descender of L-1) on the
owner-traced subset, or a high-resolution scan check of the 78v.25/26 spacing itself.
Otherwise Q12 can be marked closed negatively for the planned-alignment mechanism.

## Files

- `PRE-REGISTRATION.md` - definitions, thresholds, decision rule, written before results.
- `src/q12lib.py` - data loading, documented runs, blank presence, precision.
- `src/count_sites.py` - design-input counts.
- `src/analyze.py` - primary test, all-word test, robustness, adjacency decay.
- `src/calibrate.py` - power calibration (numpy).
- `src/secondary.py` - descenders, gap-to-gap, motivating case rank.
- `data/results.json`, `data/calibration.json`, `data/calibration.log`,
  `data/secondary.json`; `data/glyph-map/` (words.tsv, letters.tsv, pages.tsv,
  trust.tsv, README.txt; the source archive is not kept, SHA-256 above).
