# B2 - Zodiac section (f70v2-f73v): month labels, token recurrence and positional correspondence

Workstream B2 of Voynich assault, 2026-12-16. All files are in
`projects/voynich-assault-2026-12-16/wave1/b2-zodiac/`.

## 1. Question

The zodiac section contains 12 circular diagrams (f70v2 to f73v). Ten month names
(March-December) are written on them in Latin script. Questions:

1. Does the EVA transcription encode those month names?
2. Which Voynich tokens occur on each zodiac page?
3. Pre-registered: is there a Voynich token that recurs across diagrams, and
   does its position correspond to the month label? (Permutation null over
   diagram assignment.)

## 2. Data

- `ZL3b-n.txt` (Zandbergen-Landini EVA, version 3b, 2025-05-13), zodiac section
  extracted to `data/ZL_zodiac.ivtff.txt` (f70v2-f73v, 522 lines).
- `IT2a-n.txt` (Takahashi EVA-T, version 2a), same folios, extracted to
  `data/IT_zodiac.ivtff.txt` (347 lines).
- Both contain 12 diagram pages. ZL has editorial comments and clock-position
  annotations; IT has neither.
- Month-to-page assignment: ZL comments name the signs; the sign-month mapping is
  the standard one (Pisces = March ... Sagittarius = December) and matches the
  Wikipedia statement in the shared data that ten months March-December are
  written on f70v-f73v. Capricorn and Aquarius are lost (folio 74 missing).

## 3. Method

Tokens: EVA runs between '.', ',' and whitespace, after removing <!...>
annotations, <%>, <$> and @nnn; codes; `[a:b]` is resolved to its first
alternative `a`, `{...}` to its content, tokens still containing ? ! @ digits
are dropped. Two variants: all text, and nymph/star labels only (tag Lz).

Three tests were registered in `PRE-REGISTRATION.md` before any token statistic
was computed, with 10,000 permutations, seed 20261216, one-sided alpha 0.05:

- **T1 recurrence**: R = sum over tokens with d(t) >= 2 of (d(t)-1), where d(t)
  is the number of diagrams containing token t. Null: token occurrences are
  reassigned at random to diagrams with the diagram sizes fixed.
- **T2 month/sign pairs**: the only months covering two diagrams are April
  (Aries: f70v1, f71r) and May (Taurus: f71v, f72r1). Statistic J = mean Jaccard
  of the two pairs. Null: two random disjoint diagram pairs.
- **T3 clock consistency**: for tokens in >= 3 diagrams, C = mean circular
  resultant length of their clock positions. Null: clock positions shuffled
  among loci within each diagram.

## 4. Results

### 4.1 Month names in the transcription

**The month names are not encoded as text in either transcription.** They are
non-Voynich text and were not entered as loci.

- ZL documents only **3 of the 10 months**, in editorial comments:
  - f70v2 (Pisces): "Mars" ("Mars is French for March")
  - f70v1 (Aries dark): "Abril" ("Abril is Spanish for April")
  - f71v (Taurus light): "May" ("the word May in the Roman alphabet")
- IT2a contains **no comments** and **no month words** at all.
- A direct check of 21 candidate spellings (mars, abril, may, mayo, junio, julio,
  augusto, septembre, ottobre, novembre, decembre, ...) among all EVA tokens of
  the zodiac section gives **zero hits in both ZL and IT**.
- The other month-like Latin words on the pages are therefore outside the
  transcription and cannot be aligned with Voynich tokens; only the three ZL
  comments give any month-word evidence.

### 4.2 Page inventory

| page | sign | month (sign-derived) | month word in ZL | ZL loci | ZL tokens | ZL label toks | IT loci | IT tokens | IT label toks |
|---|---|---|---|---|---|---|---|---|---|
| f70v2 | Pisces | March | Mars (March) | 32 | 129 | 34 | 33 | 139 | 37 |
| f70v1 | Aries | April | Abril (April) | 17 | 85 | 25 | 17 | 86 | 26 |
| f71r | Aries | April | - | 18 | 90 | 17 | 18 | 91 | 19 |
| f71v | Taurus | May | May | 18 | 99 | 22 | 18 | 99 | 22 |
| f72r1 | Taurus | May | - | 18 | 104 | 23 | 18 | 105 | 24 |
| f72r2 | Gemini | June | - | 32 | 113 | 31 | 32 | 110 | 32 |
| f72r3 | Cancer | July | - | 34 | 162 | 40 | 34 | 163 | 47 |
| f72v3 | Leo | August | - | 33 | 115 | 34 | 31 | 111 | 34 |
| f72v2 | Virgo | September | - | 33 | 106 | 31 | 33 | 105 | 32 |
| f72v1 | Libra | October | - | 31 | 100 | 28 | 33 | 99 | 30 |
| f73r | Scorpius | November | - | 33 | 95 | 30 | 32 | 94 | 29 |
| f73v | Sagittarius | December | - | 32 | 98 | 30 | 33 | 97 | 31 |

Totals: ZL 1,296 tokens (345 label tokens), IT 1,299 tokens (363 label tokens).
Every token is in `data/tokens_zl.csv` / `data/tokens_it.csv` with page, locus,
tag and clock position.

### 4.3 T1 - recurrence across diagrams

| corpus | variant | R observed | p (one-sided) | max diagrams M | p(M) |
|---|---|---|---|---|---|
| ZL | labels | 49 | 0.990 | 4 | 1.000 |
| IT | labels | 55 | 0.986 | 5 | 0.948 |
| ZL | all text | 359 | 0.994 | 12 | 0.530 |
| IT | all text | 341 | 0.9995 | 10 | 1.000 |

**No excess recurrence.** Tokens do recur (e.g. in ZL labels 'ar', 'okeey',
'oky', 'otal', 'otaly' each appear in 4 diagrams; in IT labels 'otal' in 5),
but the observed recurrence is *lower* than under the permutation null in every
variant (upper-tail p ~ 0.99, i.e. the observed value sits in the lower tail).
The honest reading: the zodiac vocabulary is more page-specific than a
homogeneous-vocabulary null, not less. No token is a cross-diagram "key".

### 4.4 T2 - paired diagrams of the same month (the month-label test)

| corpus | variant | J observed | p | rank among 66 pairs | J(f70v1,f71r) | J(f71v, f72r1) |
|---|---|---|---|---|---|---|
| ZL | labels | 0.0385 | 0.115 | 14 | 0.0000 | 0.0769 |
| IT | labels | 0.0598 | **0.0088** | 5 | 0.0465 | 0.0732 |
| ZL | all text | 0.0799 | 0.498 | 32 | 0.0552 | 0.1046 |
| IT | all text | 0.0935 | 0.0746 | 13 | 0.0709 | 0.1161 |

The only nominally significant value is IT labels (p = 0.0088, below the
Bonferroni threshold 0.0167 for three registered tests). It **does not
replicate**: ZL labels gives p = 0.115 (and J = 0 for the Aries pair), and the
all-text variants are p = 0.50 / 0.075. With 5 effective p-values across
corpora and variants, this is best described as suggestive, not established.

### 4.5 T3 - clock-position consistency (ZL only; IT has no clocks)

C observed = 0.662, p = 0.702, 8 eligible tokens ('am', 'ar', 'okal', 'okeey',
'okeody', 'oky', 'otal', 'otaly'). **No evidence** that recurring tokens keep a
fixed clock position across diagrams.

Recurring ZL label tokens and their clock positions:

| token | diagrams | clock positions |
|---|---|---|
| ar | f70v2, f71v, f72r1, f73r | 00:00; 05:30, 09:00; 00:00; 08:30 |
| okeey | f72r1, f72r2, f72v1, f73r | 04:00; 02:00; 11:30; 01:00 |
| oky | f70v2, f72v3, f73r, f73v | 11:30; 11:30; 03:00; 01:00 |
| otal | f70v1, f70v2, f72r2, f73r | 05:00, 09:00; 05:30; 10:30; 06:00 |
| otaly | f70v1, f70v2, f72v3, f73r | 03:30; 04:30; 08:30, 09:30; 11:00, 11:15 |
| am | f70v1, f70v2, f71v | 10:30; 10:00; 07:00 |
| okal | f72r2, f72v1, f73v | 01:00, 11:45; 05:00; 02:30 |
| okeody | f72v2, f73r, f73v | 07:00; 11:30; 10:00 |

Isolated coincidences exist ('ar' at 00:00 on f70v2 and f72r1; 'oky' at 11:30 on
f70v2 and f72v3) but the overall statistic shows no consistency.

## 5. Limitations

- **Month names are largely not in the transcription.** Only 3 of 10 are
  documented (ZL comments); IT has none. The page-to-month assignment relies on
  sign identity from ZL comments and the standard zodiac-month mapping, not on
  the written words themselves.
- **Labels are often unique names.** Each diagram has its own nymph labels, and
  the month names are unique per diagram (except April and May), so a direct
  token-to-month correspondence cannot be tested. Only the April (Aries) and May
  (Taurus) pairs are testable.
- **The month word has no locus or clock coordinate**, so "position corresponds
  to month label" can only be tested indirectly (pair similarity, clock
  consistency), not as a literal position match.
- Low power: 12 diagrams, 17-47 label tokens per page, mostly unique tokens.
  Multiple comparisons across 3 tests, 2 corpora and 2 variants.
- ZL and IT readings differ slightly (1,296 vs 1,299 tokens), and only ZL has
  clock positions (approximate, "clock position is that of nymph (approx)").
- The T1 null assumes exchangeability of all token occurrences; because words
  repeat within a page, it asks "is vocabulary shared across pages more than a
  homogeneous vocabulary would be", which is exactly what was reported.
- Normalisation (first alternative in [a:b], dropping uncertain tokens) affects
  a small fraction of tokens.

## 6. Next test

1. Read the month words from the high-resolution scans (NAS) and register their
   exact positions on each diagram; then test whether the nymph label nearest a
   month word belongs to a shared token family across diagrams.
2. With all 12 month-word positions known, run a Mantel test of label-set
   similarity against zodiac adjacency over all 66 diagram pairs (more power than
   the two pre-registered pairs).
3. Use the non-zodiac astronomical pages (f67r-f69v) as a control corpus for the
   T1 recurrence statistic.

## 7. Files

- `PRE-REGISTRATION.md` - registered tests, statistics, thresholds, seed.
- `data/ZL_zodiac.ivtff.txt`, `data/IT_zodiac.ivtff.txt` - extracted sections.
- `data/tokens_zl.csv`, `data/tokens_it.csv` - every token with page, locus, tag,
  clock position, raw and normalised form.
- `data/analysis_output.txt` - raw output of the registered tests.
- `data/descriptives.json` - per-page inventory and recurring-token lists.
- `src/parse_zodiac.py`, `src/analyze.py`, `src/descriptives.py`.
