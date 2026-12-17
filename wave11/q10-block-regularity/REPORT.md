# Q10 - Block regularity: what survives the choice of cuts and units?

**Short French abstract.** La question Q10 (étude 153 du dépôt Codex) demande quelle part de la
régularité « quatre blocs de trois lignes ont 187 caractères EVA » survit au choix des coupures et
des unités. Sur ZL3b et IT2a, la régularité n'est conservée que par les comptages en atomes EVA :
5 des 13 définitions d'unités pré-enregistrées la conservent, 8 la font tomber (unités groupées,
mots, ponctuation, signe inconnu compté zéro, glyphes v101). Elle est plus fragile encore aux
coupures : 0,31 % des 10 206 décalages ±1 d'une frontière la conservent. Sous permutation des
lignes, p ≈ 0,0013. C'est un accident local du comptage en atomes à une coupure précise ; seule
la longueur de ligne quasi constante (~62 atomes) survit.

## Question and source

Open question Q10 of `alxbouchard/voynich-research` (French): *"S153: four groups of three
lines have 187 EVA characters; what share of this regularity survives the choice of cuts and
units?"* Source: `docs/PISTES.md`, entry "Après l'étude 153", referring to study 153 =
`research/2026-12-15-dix-figures/` (`RAPPORT.md`, `METHODS.md`, `resultats/blocks.csv`).
The nine margin marks s d q s o l k r s on f76r delimit ten blocks of the first paragraph; the
block character counts attracted attention **after the fact** (`187` four times).

## Data

Shared read-only editions in `tmp/voynich-2026-12-16/`, hashes verified against the pins of
`data153.py`:

| Edition | File | SHA-256 (first 16) | Use |
|---|---|---|---|
| ZL3b (Zandbergen-Landini, EVA) | ZL3b-n.txt | bf5b6d4ac1e3a51b | primary |
| IT2a (Takahashi, EVA-T) | IT2a-n.txt | 7f27a8b0feed8f6d | primary |
| GC2a (v101 transcription) | GC2a-n.txt | b09570cb6c993bc2 | secondary unit variant |

f76r records 1-38: 29 P0 lines and 9 L0 marks at records 4 7 10 14 18 22 27 31 37, block sizes
[3,2,2,3,3,3,4,3,5,1]. Counting rule identical to `data153.py`: EVA atoms of the concatenated
lines, punctuation stripped, a bracketed alternative counted once, `?` counted once.

## Method

The design was fixed in `PRE-REGISTRATION.md` before the formal run (the file also lists what
had already been seen during design). Statistics on the ten block totals:

- **T** = maximum multiplicity of any block total. Observed T = 4 (value 187).
- **E** = 1 iff blocks 1, 5, 6, 8 are equal and this value is the unique modal total.
- **R** = range of totals among blocks of exactly three lines (observed R = 1: 186-187).

Decision rules: a choice "reproduces" the regularity iff T >= 4; exact-pattern survival
requires E = 1; null p-value = fraction of random configurations with T >= 4. Grid: 13 unit
definitions x cut families (real cuts, marks counted as text, single-boundary shifts, all
independent -1/0/+1 shifts, drop-one-mark, random cuts, line permutation, manuscript-wide
windows). Code: `src/voynich_parse.py`, `src/q10_analysis.py`, `src/q10_extra.py`.

## Results

### Positive control

The base configuration (ZL atoms, real cuts) reproduces `blocks.csv` exactly:
[187, 128, 127, 186, 187, 187, 260, 187, 306, 30], total 1,785 atoms. IT2a gives the same ten
totals although 4 of the 29 lines differ between editions (lines 17, 18, 27, 28, by +-1 in
compensating pairs). The agreement of block totals across editions is therefore partly
coincidental compensation, not per-line agreement.

### Unit grid (13 pre-registered definitions, real cuts)

| Unit | Definition | Block totals | T | E | R |
|---|---|---|---:|---:|---:|
| U01 | ZL atoms (base) | 187 128 127 186 187 187 260 187 306 30 | **4** | 1 | 1 |
| U02 | IT atoms | same as U01 | **4** | 1 | 1 |
| U03 | ZL grouped units (ckh cth cph cfh ch sh = 1) | 163 119 118 164 163 168 228 165 269 26 | 2 | 0 | 5 |
| U04 | IT grouped units | 163 118 114 164 163 164 228 165 257 26 | 2 | 0 | 2 |
| U05 | ZL words (split at .) | 33 25 26 35 33 34 46 35 60 6 | 2 | 0 | 2 |
| U06 | IT words (split at .) | 36 25 27 38 37 34 52 38 65 6 | 2 | 0 | 4 |
| U07 | ZL atoms + mark sign in preceding block | 188 129 128 187 188 188 261 188 307 30 | **4** | 1 | 1 |
| U08 | ZL atoms + punctuation counted | 221 152 153 222 220 219 309 223 370 35 | 1 | 0 | 4 |
| U09 | ZL atoms, first alternative | same as U01 | **4** | 1 | 1 |
| U10 | ZL atoms, last alternative | same as U01 | **4** | 1 | 1 |
| U11 | ZL atoms, unknown counted 0 | 187 128 127 186 187 186 260 187 306 30 | 3 | 0 | 1 |
| U12 | GC v101 glyph characters | 155 116 102 146 151 158 210 148 245 24 | 1 | 0 | 12 |
| U13 | ZL words (split at . and ,) | 37 26 28 39 36 35 53 39 69 6 | 2 | 0 | 4 |

**5 of 13 units (38%) keep T = 4 and E = 1; 8 of 13 break it.** U09 and U10 coincide with U01
because every bracketed alternative in this paragraph is a single character; U07 differs from
U01 only by +1 on blocks 1-9. The regularity therefore survives only in EVA atom counts:
coarser units (grouped signs, words), a punctuation-inclusive count, counting the unknown as
zero, and v101 glyph segmentation all destroy it.

### Cut grid

- **Single-boundary shifts** (+-1 line, 17 valid variants): only 5 keep T = 4 (mark 2 +-1,
  mark 3 +-1, mark 9 -1); the other 12 fall to T <= 3 (mark 5 falls to 2).
- **Drop one mark** (9 variants): T = 4 survives only when marks 2, 3 or 9 are dropped (3/9).
- **All independent -1/0/+1 shifts** (10,206 valid combinations): T >= 4 in 32 (0.31%), all
  with E = 1; T >= 3 in 4.1%.
- **Combined over units and shifts** (13 x 10,206 cells): 0.23% reproduce T = 4.

### Nulls and base rate

| Control | Result |
|---|---|
| Random cuts (10,000 draws, seed 1010) | p = 0.0020; 100k draws, seed 2026: 0.00165 |
| Line permutation, real sizes (10,000 draws) | p = 0.0010; 100k draws, seed 2026: 0.00131 |
| Manuscript-wide 29-line windows (3,502) | T = 4 in 2 (0.057%); T >= 3 in 0.46% |
| Near-equality under permutation | P(R <= 1) = 0.0006; P(R <= 2) = 0.0032 |

So the atom-count regularity is genuinely unusual under the matched nulls (p ~ 0.001), but the
window base rate is computed on ordinary text with a different line-length distribution and is
only indicative.

## Interpretation

The observed regularity is real for one metric - EVA atom positions - at one exact cut
placement. It does not survive a change of unit (grouped signs, words, v101 glyphs) nor a
one-line move of most boundaries. What survives everywhere is much weaker: every multi-line
block has 61-65 atoms per line (the paragraph is justified to a roughly constant line width,
per-line rates 62.33 64 63.5 62 62.33 62.33 65 62.33 61.2 30). The exact 187 coincidences are a
local accident on top of that constant line length, not a robust property of the text.

## Limitations

- The value 187 and the statistic T were chosen after seeing `blocks.csv`; the permutation
  p-value does not correct for that post-hoc choice, only for line ordering.
- The +-1 boundary shifts model cut uncertainty; they do not claim the marks are misplaced.
- EVA atoms are transcription positions, not physical glyphs; v101 (U12) is closer to glyph
  segmentation and gives T = 1.
- The permutation null keeps this paragraph's tight line-length multiset; the p-value is a
  statement about this paragraph only.
- A single paragraph; no generalization to other marked passages.
- Alternatives are counted once; here all are single-character, but other pages differ.

## Next test

Pre-register, before looking, a variance-ratio statistic (within-block variance of per-line
atom counts under the marks versus random cuts with the same block sizes) and run it on every
L0-delimited paragraph of the manuscript, with the v101 glyph count as a second unit. This
would test whether marks systematically delimit more uniform blocks than chance - a claim
that the present exact-equality statistic cannot support.

## Files

`PRE-REGISTRATION.md` - frozen design · `src/voynich_parse.py` - IVTFF parser ·
`src/q10_analysis.py` - pre-registered grid · `src/q10_extra.py` - supplementary numbers ·
`data/units.csv`, `data/cuts.csv`, `data/shift-summary.csv`, `data/nulls.csv`,
`data/summary.json`, `data/extra.json` · `data/codex-153/` - fetched Codex source files
(PISTES.md, RAPPORT.md, METHODS.md, PROTOCOLE.md, COTATION.md, data153.py, blocks.csv).
