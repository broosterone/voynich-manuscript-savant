# Q18 - PRE-REGISTRATION

Workstream Q18, wave 16, Voynich assault, 2026-12-16.
Written before any confirmatory statistic (permutation score, p-value, simulation
power) of this workstream was computed. Descriptive design inputs already
observed while sizing the test are listed in section 10; no test statistic has
been evaluated.

## 1. Question

From `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`, Q18 (Codex repo
`docs/PISTES.md`, after study 145):

> S145: do not reuse the same forms to tune the abbreviation control; the space
> above a first line varies with where the previous paragraph ends - another
> prediction on the scribe's gesture.

Two clauses:
- **C1 (method):** a control that tunes an abbreviation procedure and the forms
  it later evaluates must be disjoint, otherwise the control is circular.
- **C2 (empirical):** the blank above a paragraph's first line depends on where
  the previous paragraph's last line ends horizontally; a scribe drawing a
  one-legged gallows (`p`, `f`) to profit from that blank should place more
  `p f` beyond the previous line's ink end - and this should follow the actual,
  moving end, not just "paragraph start".

Codex study 146 (`research/2026-12-15-blanc-au-dessus`) tested C2 on the scans
of quire 20 and reported a positive association for the `p f` choice and for
`k`/`t` crossbar height. This workstream re-tests the C2 prediction from the
transcriptions alone (no image measurement), as the text layer allows.

## 2. Data

Read-only: `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt`
(ZL, EVA; primary), `IT2a-n.txt` (IT, EVA-T; replication), parsed with the
IVTFF parser copied from `wave8/h1-line-filling/src/ivtff.py`.
GC2a excluded (v101, not EVA-comparable). ZL and IT are two editions of the same
document, not independent witnesses.

## 3. Population

P0 paragraph lines only (`meta[1:] == "P0"`). A **pair** is a paragraph-start
line L (contains `<%>`) immediately preceded on the same page by line number
n-1, itself a P0 line containing `<$>` (study 146 rule). Exclusions, fixed in
advance:
- the whole of f115r (disputed hand boundary, study 144);
- L with fewer than 3 tokens;
- L where `<%>` is not before the first token.

## 4. Sites

A **site** is one standalone `k t p f` occurrence in a token of L that is:
not the first token of L; a clean token (`^[a-z]+$`); contains exactly one
standalone gallows; the gallows is not part of a `ckh cth cph cfh` cluster
(i.e. not `c` + gallows + `h`). The site coordinate is the character offset of
the gallows centre (token start + index + 0.5 EVA units). The first token and
multi-gallows tokens are excluded, as in study 146.

## 5. Endpoint and zone code

For a pair (previous line A, first line L): **E = width of A** in EVA units
(sum of token lengths + one space per gap) = offset of the end of A's last
character, i.e. the text-layer proxy of the "upper ink end" of study 146.

For a site at coordinate x: `d = x - E`.
Primary margin `m = 1` EVA unit:
- `c = +1` if `d >= m` (after the end),
- `c = -1` if `d <= -m` (under the line above),
- `c = 0` otherwise (dead zone, kept in the calculation).

## 6. Primary statistic

For each line L with sites i = 1..n_L, `g_i = 1` for `p` or `f`, 0 for `k` or `t`.
With `c` the line mean of c and `g` the line mean of g:

`S = sum over lines, sum over sites (c_i - mean(c)) (g_i - mean(g))`

Lines with zero variance in c or g contribute 0.

**Permutation scheme** (study 146): on each page, reassign one entire endpoint E
per eligible paragraph-start line by independently shuffling the E values of that
page's pairs. Positions, tokens, glyphs and their frequencies stay fixed.
B = 19,999. One-sided p = (1 + #{S_perm >= S_obs}) / (1 + B).

## 7. Decision rules (primary, ZL)

- **SUPPORTED** if S_obs > 0, p <= 0.005 (study 146 threshold), and the sum is
  positive in at least 5 of the 6 page-order sextiles of eligible lines and
  remains strictly positive when each sextile is removed in turn.
- **NOT SUPPORTED** otherwise.
- IT replication (same rule, independent permutations): reported separately;
  "replicated" only if IT p <= 0.005 with the same sign. Since ZL and IT are one
  document, this is a transcription-robustness check, not an independent
  replication of the manuscript.

## 8. Controls (all reported)

1. **Displacement** (study 146): same statistic with E replaced by the endpoint
   of the neighbouring paragraph start on the same page (previous, and next).
   If a displacement gives a significant positive score, the primary is not
   credible. Expected: near zero.
2. **Negative margins / continuous**: m = 0, 2, 4 and c = clip(d/4, -1, +1).
   Reported with permutation p (Bonferroni over the 4 variants is descriptive;
   only m = 1 is confirmatory).
3. **Quire-20 subset** (folios 103-116, the population of study 146).
4. **Identical lines**: pairs whose first-line token sequence is identical in ZL
   and IT.
5. **Simulation calibration** (500 new replicates per condition, 999 common
   permutations, study 146 design):
   - positive: odds(p f after vs under) multiplied by 4, geometric mean held in
     the dead zone;
   - null: no effect;
   - inverse: odds divided by 4.
   Required: >= 80% positive decisions in the positive condition, <= 2% in the
   null and inverse conditions (same threshold as study 146). If calibration
   fails, no inference is drawn from the observed score.

## 9. Interpretation fixed in advance

- A positive primary result supports C2 in the text layer: the `p f` choice
  follows the moving end of the previous paragraph, which a pure
  "paragraph-start convention" would not produce.
- A negative primary result does not refute study 146's image measurement; it
  says the EVA-width proxy is insufficient. The question then stays open for
  material measurement only.
- Either way, C1 is treated as a logical constraint: `p` and `f` are the only
  one-legged gallows in EVA, so the C2 test necessarily consumes exactly the
  forms an abbreviation test needs. The two hypotheses cannot both be evaluated
  on the same occurrences without conditioning; the report states which
  occurrences each test uses and what remains separable.

## 10. Design inputs already observed (descriptive, not results)

ZL, P0 pairs, f115r excluded, m = 1:

| zone | sites | p+f | p+f share | k | t | p | f |
|---|---:|---:|---:|---:|---:|---:|---:|
| under (d <= -1) | 1229 | 213 | 17.3% | 669 | 347 | 158 | 55 |
| dead zone | 71 | 13 | 18.3% | 31 | 27 | 9 | 4 |
| after (d >= +1) | 886 | 316 | 35.7% | 292 | 278 | 253 | 63 |

IT, same rules: 2227 sites; under 1277 sites 17.5% `p f`; dead zone 66 sites
16.7%; after 884 sites 35.2%. All P0 lines together: `p f` share 8.3% (ZL) and
8.4% (IT). These raw shares are confounded by position within the line and are
not a test; the permutation statistic of section 6 is.
