# B6 line grammar: position classes in the Voynich text and three generator controls

Workstream B6 of the Voynich assault, 2026-12-16. Folder: `wave2/b6-line-grammar/`.
Pre-registration: `PRE-REGISTRATION.md` (written before any position statistic was computed).

## Question

Do EVA word forms depend on their position inside a line (first, second, middle,
penultimate, last) and on whether the line starts a paragraph, and do those
dependencies exceed what simple generators produce? No word is assigned a
meaning anywhere in this workstream.

## Data

| file | alphabet | P-type lines | lines with n>=5 | clean tokens in T1 |
|---|---|---|---|---|
| ZL3b-n.txt (md5 1b9c653b4194b6841cb2f010558de1c8) | EVA- | 4,130 | 3,658 | 33,243 |
| IT2a-n.txt (md5 0e7b3a6a3053c7d35a52feed8ff103de) | EVA-T | 4,118 | 3,639 | 32,844 |

Only paragraph-type lines (IVTFF meta letter `P`) are used; labels (`L`), radial
(`R`) and circular (`C`) text are excluded. A token is counted only if it matches
`^[a-z]{1,20}$` after lowercasing; `?`, `@`, apostrophes and bracket leftovers
are dropped, but keep their position slot. Lines shorter than 5 tokens are
excluded from position tables (472 / 479 lines). First-word table: 4,064 words
(261 paragraph-initial, 3,803 continuation).

## Method

- Suffix classes, longest match first: `-edy, -dy, -aiin, -ey, -ol, -ar, -al, -or, -in`, else `other`.
- Position on the full token list: first = 1, second = 2, penultimate = n-1,
  last = n, middle = 3..n-2.
- Effect sizes: Cramer's V = sqrt(chi2/(N*min(r-1,c-1))); normalized mutual
  information NMI = I(suffix; position)/H(suffix).
- Controls, all with the real line lengths: (a) 1,000 shuffles of the words
  across lines (preserves the unigram distribution exactly); (b) 200 word-bigram
  Markov chains trained on the corpus, P = 0.8*bigram + 0.2*unigram backoff;
  (c) 200 self-citation texts in the style of Timm/Schinner (cite a produced
  word, recombine its prefix with another word's tail, p_copy = 0.25).
- Decision rules (fixed in advance): GRAMMAR if V >= 0.10 (0.08 for the
  first-word table) and V > max(shuffle); EXCEEDS a generator if
  V > max(generator) + 0.02.

## Results

### T1 - suffix class x position (ZL, N = 33,243)

| suffix | first | second | middle | penult | last | total |
|---|---|---|---|---|---|---|
| edy | 351 | 444 | 2,469 | 469 | 215 | 3,948 |
| dy | 153 | 170 | 1,255 | 221 | 371 | 2,170 |
| aiin | 463 | 325 | 1,861 | 457 | 314 | 3,420 |
| ey | 370 | 520 | 2,209 | 301 | 128 | 3,528 |
| ol | 378 | 424 | 1,841 | 297 | 156 | 3,096 |
| ar | 258 | 237 | 1,334 | 298 | 175 | 2,302 |
| al | 115 | 156 | 1,058 | 221 | 221 | 1,771 |
| or | 362 | 276 | 1,002 | 185 | 100 | 1,925 |
| in | 252 | 169 | 1,089 | 210 | 173 | 1,893 |
| other | 896 | 912 | 4,662 | 961 | 1,759 | 9,190 |
| total | 3,598 | 3,633 | 18,780 | 3,620 | 3,612 | 33,243 |

V = **0.1127**, chi2 = 1,689.2 (df 36, p < 1e-300), NMI = **0.0117**
(MI = 0.0364 bits, H(suffix) = 3.100 bits). Expected count in the last column is
10.9% of the row total: -edy appears 215 times at line end instead of ~429
(0.50x), -dy 371 instead of ~236 (1.57x), `other` 1,759 instead of ~999 (1.76x).
Largest standardized residuals: other/last +30.0, ey/last -14.6, edy/last -11.7,
or/first +11.6, ol/last -10.9, dy/last +9.6, edy/middle +8.2, ey/middle +7.8,
ey/second +7.7, al/first -6.0, dy/first -5.9, aiin/first +5.4, ol/second +5.2,
aiin/penult +4.9, ar/last -5.2.

### T2 - first word: paragraph-initial vs continuation line (ZL, N = 4,064)

Paragraph-initial lines are 6.4% of the first-word sample. V = **0.1204**,
chi2 = 59.0 (df 9, p = 2.1e-09), NMI = 0.0031. Residuals: -dy +5.2 and -ar +2.5
are enriched in paragraph-initial position; -ey -3.1, -aiin -2.7, -edy -2.1 and
-in -1.8 are depleted.

### T3 - continuation lines only (removes the paragraph-initial confound)

V = **0.1148**, chi2 = 1,635.9 (df 36), NMI = 0.0122, N = 31,021. Same effect
without any paragraph-start words.

### T4 - replication on IT2a (N = 32,844)

V = **0.1214**, chi2 = 1,935.8 (df 36), NMI = 0.0134. Per-suffix line-final odds
ratios agree with ZL: Spearman rho = **0.988** (p = 9.3e-08) over the ten classes.

### Controls

| table | observed V | shuffle max (p99) | Markov max (p99) | self-citation max (p99) |
|---|---|---|---|---|
| T1 position (ZL) | **0.1127** | 0.0224 (0.0208) | 0.0216 (0.0213) | 0.0222 (0.0208) |
| T2 first word (ZL) | **0.1204** | 0.0817 (0.0711) | 0.0792 (0.0694) | 0.0784 (0.0759) |
| T3 continuation (ZL) | **0.1148** | 0.0237 (0.0217) | 0.0227 (0.0223) | 0.0226 (0.0225) |
| T4 position (IT) | **0.1214** | 0.0236 (0.0212) | - | - |

The generators sit essentially on the shuffle floor for the position table:
none of them produces position structure. For the first-word table the noise
ceiling is higher (small N, df 9), and the generators are again at that ceiling.

### Per-suffix line-final odds ratios (last vs middle, ZL, 99.5% bootstrap CI)

| suffix | OR | 99.5% CI | outside all generator ranges? |
|---|---|---|---|
| dy | 1.60 | 1.34-1.90 | yes (confirmed) |
| other | 2.87 | 2.61-3.18 | yes (confirmed) |
| ey | 0.28 | 0.21-0.35 | yes (confirmed) |
| ol | 0.42 | 0.32-0.53 | yes (confirmed) |
| or | 0.51 | 0.37-0.66 | yes (confirmed) |
| ar | 0.67 | 0.52-0.84 | yes (confirmed) |
| edy | 0.42 | 0.34-0.51 | no (inside self-citation range 0.17-5.16) |
| aiin | 0.87 | 0.72-1.02 | no (CI includes 1) |
| in | 0.82 | 0.64-1.01 | no (CI includes 1) |
| al | 1.09 | 0.86-1.33 | no (CI includes 1) |

### Where the effect lives

Cramer's V of column subsets of T1: last vs middle **0.228**, first vs middle
0.104, second vs middle 0.066, penultimate vs middle 0.057; whole table without
the last column 0.068, without the first column 0.126. The grammar is dominated
by line edges, the last word most of all, with weaker second and penultimate
effects.

### Inside the `other` class

The line-final enrichment of `other` is driven by `-am` (473 of its 649
occurrences at line end, 4.5x expected), `-ry` (3.9x) and `-ly` (2.5x);
`-eo` and `-ho` are almost absent at line end (0.05x). Mean word length is
4.69 at line end vs 4.95 in middle positions.

### Exploratory (no claim)

- Currier A pages: V = 0.1217 (N = 10,253); Currier B pages: V = 0.1214
  (N = 22,573). The grammar is the same in both languages/sections.

## Verdict

Position grammar is real, replicates across both transcriptions, and **exceeds
all three generators**:

- T1: V = 0.1127 is above the pre-registered 0.10 floor and 5x the highest
  control value (0.0224); with the +0.02 margin it exceeds Markov and
  self-citation. Verdict: *exceeds generators*.
- T2: V = 0.1204 passes the 0.08 floor, exceeds the shuffle maximum 0.0817
  and each generator's maximum + 0.02 (0.0992 Markov, 0.0984 self-citation).
  Verdict: *exceeds generators*, but with a smaller margin than T1 - this is
  the weaker of the two positive results.
- T3: same as T1 (V = 0.1148). Verdict: *exceeds generators*.
- T4: V = 0.1214 passes GRAMMAR on IT and the ZL/IT odds ratios correlate at
  rho = 0.988 >= 0.7. Verdict: *replicated*.

The honest counterweight: NMI is only 0.0117 for T1, i.e. position explains
about 1.2% of suffix entropy. The effect is highly reliable and not reproduced
by simple generators, but it is a weak constraint, not a language-like
positional morphology. Six of the ten suffix classes show confirmed line-final
effects; -edy is strongly line-final-depleted (OR 0.42) but its generator range
is wide under self-citation, so it misses the strict confirmation rule.

## Limitations

- The controls are deliberately neutral generators. A generator with explicit
  line-boundary states would trivially reproduce edge effects; the result says
  the grammar is not implied by unigram, word-bigram or self-citation
  statistics, not that no mechanism could produce it.
- EVA suffix classes are conventional and `other` is heterogeneous; the largest
  single driver inside it is `-am`.
- ZL and IT agree on only 47.5% of line token lists (B1), but the line-final odds
  ratios replicate at rho = 0.988, so the conclusion is not an artefact of one
  transcription.
- GC2a (v101 alphabet) was not used for token-level comparison.
- Lines with fewer than 5 tokens are excluded, and in 5-token lines `middle` is
  a single slot.
- The A/B split is exploratory and pages without a `$L` header tag are excluded.

## Next test

1. Char-level order-3 Markov with explicit line-boundary tokens, to see whether
   a stronger morphological generator can close part of the gap.
2. Is line-final `-am` a line-end marker or a paragraph-end marker? Cross
   last-word endings with paragraph-final lines (`=Pt`).
3. Calibrate V on natural-language reference texts (Latin, Italian) and on known
   cipher outputs, to know whether V = 0.11 is large or small for real language.
4. Section-wise grammar (herbal, balneological, zodiac) and a GC2a replication
   after alphabet mapping.

## Reproduction

```bash
cd wave2/b6-line-grammar
python3 src/build_dataset.py      # parse shared IVTFF files -> data/lines_*.jsonl
python3 src/analyze.py             # tables, effect sizes, controls (seeded 20261216)
python3 src/supplement.py          # replication rho, partitions, other-endings, A/B
```

Files: `src/ivtff.py` (reused from wave1/b1-corpus), `src/lib.py`,
`src/build_dataset.py`, `src/analyze.py`, `src/supplement.py`;
tables in `data/`; `PRE-REGISTRATION.md` fixes the thresholds.

### Deviation from the pre-registration

The self-citation generator was specified to start its vocabulary from the first
clean corpus word. A debug run showed that this provably freezes the final
character of every word (all donor tails end with the same glyph), which makes
the control degenerate (V undefined). Before any comparison with the real text
was computed, the citation pool was changed to the first 200 distinct clean
corpus words; all other parameters are as pre-registered.
