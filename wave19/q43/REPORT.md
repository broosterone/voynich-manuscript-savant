# Q43 - A lengths-only lead cannot become a reading (S115)

**Workstream Q43, wave 19, 2026-12-17.** Folder: wave19/q43/.
Pre-registration: PRE-REGISTRATION.md, saved before any statistic below was computed.
No word is assigned a meaning.

## Question

Q43 of the open-questions map (wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md):

> S115: a lead that keeps only lengths, or chooses several conventions after the fact,
> does not provide a reading.

Source entry: docs/PISTES.md, "Après l'étude 115", which points to
research/2026-12-14-herbier-en-vers/BILAN.md and RELECTURE.md.
Our relevant wave: wave8/h2-length (status "partial" in the map).

What S115 did: ten consecutive lines of f84v (23-32) have exactly the word counts of
Macer Floridus betony verses 441-450 (7,6,6,6,6,6,6,6,7,7) - the only 10-line length match
among 2,371,208 pairs (1,052 verse starts x 2,254 manuscript windows). But f84v.28 repeats
one group (shedy) where the edition has two different words (non, variis; reversed:
vitiis, modicum). The study also replayed the method on the 1478 Wellcome MS.458 copy of
the Macer: 0/42 successes under the strict rule, and after the length-tolerant rule and a
manual review only 6 overlapping windows remain, one of them a repeated material error
(uel read as gradu). Their protocol already states the principle: "Une coïncidence de
longueurs ne constitue pas une lecture".

## Sources read

From alxbouchard/voynich-research (main branch, fetched 2026-12-17; full hashes in Files):

- docs/PISTES.md (S115 entry), research/2026-12-14-herbier-en-vers/: BILAN.md, RELECTURE.md,
  RAPPORT.md, METHODS.md, PROTOCOLE.md, TEMOIN.md, BLANCS.md, RESULTATS.csv,
  check115.py, blanks115.py, collate115.py, controls.py, copies.py,
  resultats/05-espaces/{ten,witness,versions}.csv, resultats/04-manuscrit/{limits,summary}.csv,
  resultats/06-collation/pairs.csv
- research/2026-11-18-opcheor-paralleles/latin/vers.tsv (the Macer verse index)

Ours: wave8/h2-length/REPORT.md, wave8/h1-line-filling/REPORT.md.

## Methods (fixed in PRE-REGISTRATION.md before computing)

- **A (primary).** The length-matching segmentation of f84v.23-32 gives 63 groups against the
  63 words of verses 441-450. For every one of the 2^10 per-line orientation conventions
  (each line direct or reversed), map each group occurrence to a Latin word and count the
  *conflicted* group forms (a form mapped to at least two different words). Positive control:
  the same verses re-encoded by a random injective simple substitution; negative control: two
  frequent words merged onto one token.
- **B.** Count exact 10-line length matches between manuscript windows and verse windows
  (never crossing a notice), and calibrate by 200 permutations of the verse order within each
  notice. Two variants: all 10-line windows, and the S115 scan (18-line windows, 1,052
  starts). Each with commas joined (exact) and with the maximum over comma vectors (within
  ranges - the most favourable bound).
- **C.** Number of comma-segmentation vectors matching the target lengths, at 10 and 12 lines.
- **D.** Link to our H2 and H1 results (no new computation).

## Results

### A. No orientation convention yields a reading

| transcription | matching comma vectors | occurrences / distinct / repeated forms | C_min over 1,024 orientations | orientations with 0 conflicts | readings forced for shedy (best orientation) |
|---|---|---|---|---|---|
| ZL | 1 of 8 | 63 / 48 / 10 | **10** | **0** | ejus, idem, lacrymas, non, variis (5) |
| IT | 1 of 1 | 63 / 47 / 10 | **10** | **0** | capitis, ejus, idem, lacrymas, non, variis (6) |

Every repeated form (10 in each transcription) is conflicted under the best convention, and
no orientation avoids conflicts. The minimum is not an artefact of the statistic: with a
simple substitution of the same verses, C_min = 0 in 100/100 trials, and a deliberately
merged token is detected (C_min >= 1) in 100/100 trials.

### B. The 10-line length coincidence is chance-level (pre-registered null)

200 within-notice verse permutations; observed counts against the null:

| scan | edition | variant | observed | null mean (sd) | null max | p |
|---|---|---|---|---|---|---|
| all 10-line windows | ZL | exact | 0 | 0.315 (0.571) | 3 | 1.000 |
| all 10-line windows | ZL | within ranges | 1 | 3.585 (2.339) | 14 | 0.965 |
| all 10-line windows | IT | exact = within | 1 | 0.325 (0.599) | 3 | 0.269 |
| S115 scan (18 lines, 1,052 starts) | ZL | exact | 0 | 0.130 (0.391) | 3 | 1.000 |
| S115 scan (18 lines, 1,052 starts) | ZL | within ranges | 1 | 1.255 (1.187) | 9 | 0.731 |
| S115 scan (18 lines, 1,052 starts) | IT | exact = within | 1 | 0.115 (0.349) | 2 | 0.109 |

The single 10-line match is what chance produces at this number of comparisons: no p-value
is below 0.05, and in the most generous ZL variant the observed count is *below* the null
mean. The repo explicitly declined to infer a chance probability for this match; this is the
missing calibration. (Exploratory, not pre-registered: a manuscript-side null that shuffles
line lengths within each face gives p = 1.0 for ZL and p = 0.055 for IT - still not
significant, and significance would not create a reading.)

### C. How many conventions match

| lines | ZL commas / vectors / matching | IT commas / vectors / matching |
|---|---|---|
| f84v.23-32 vs verses 441-450 | 3 / 8 / **1** | 0 / 1 / **1** |
| f84v.23-40 vs verses 441-452 | 7 / 128 / **0** | 0 / 1 / **0** |

In ZL the 10-line match needs exactly one of the eight comma vectors; in IT no choice is
needed. Extending to 12 lines, no convention matches at all (the match dies at line 11:
f84v.33 has 8 groups against 6 words, and ten.csv records the same failure). A further
length match reappears at f84v.40 against verse 458 - length coincidences recur.

At a fixed pair of starts, the conventions the protocol itself leaves free (per-line
reversal, 2^12, and comma segmentation, 2^7) already span 524,288 alignment variants; over
the S115 scan (1,052 x 1,086 ZL windows) that is of order 6 x 10^11. This is the "several
conventions after the fact" space in numbers.

### D. Link with our waves

- **H2 (length control).** Conditioning on the exact lengths of adjacent words leaves 0.1595
  of the 0.1857 bits of glyph-boundary dependence in ZL (r = 0.859, 14% explained,
  p = 0.005): NOT LENGTH-MEDIATED, replicated in IT. Adjacent word lengths are only weakly
  chained (Delta = 0.019 bits vs 0.006 in Latin). A lead that keeps only lengths keeps the
  weakest channel of the text.
- **H1 (line filling).** Length-based packing reproduces neither the line-final register nor
  the boundary MI; the line-final profile shows no single length direction.

## Verdict

**Q43 is CLOSED as a methodological principle, with a stronger conclusion than S115's own.**

1. The one length-only candidate in the whole manuscript is not statistically special
   (p = 0.11-1.0 against a within-notice null; in the S115 scan the null mean is 0.1-0.3
   matches against 1 observed, and across all variants 0-3.6).
2. Even granting it, no reading exists: over all 1,024 per-line orientation conventions and
   all length-matching segmentations, at least 10 repeated forms must read two different
   Latin words in both transcriptions; zero conventions avoid it.
3. The match itself is convention-dependent in ZL (1 of 8 comma vectors) and evaporates at
   12 lines (0 of 128).

What is missing, and why no further progress is possible from text alone: to turn a
length-only lead into a reading one must fix, independently of the data, which word a
repeated group may read - i.e. an external key, a second copy, or a gloss. The text itself
cannot supply it: any rule flexible enough to absorb the 10 conflicts (a polyvalent group)
stops making predictions, which is exactly the "chooses several conventions after the fact"
case. The S115 replay on the real MS.458 copy shows the same ceiling from the other side:
even when the underlying text *is* the edition, the method recovers only 6 overlapping
windows after review. No additional computation on the Voynich text can change this;
only an external witness can reopen the lead.

## Limitations

- Our window counts differ slightly from resultats/04-manuscrit/limits.csv (1,086 + 1,068 =
  2,154 vs 1,136 + 1,118 = 2,254); the repo's exact P0 filtering is not fully documented in
  the files we fetched. The verse-start count (1,052) matches exactly; no p-value is below
  0.05 (smallest 0.109), and the qualitative picture - observed count at or below the null
  mean - is the same in every variant, so no conclusion depends on the difference.
- The null is a within-notice verse shuffle; it preserves each notice's length distribution
  but not longer-range verse structure. An exploratory manuscript-side null agrees.
- The conflict count depends on transcription choices; ZL and IT differ in a few forms
  (shdy/shedy, sain/soin, chal/cheel) yet give the same C_min = 10.
- The Macer edition is one recension with one word-per-group, one-verse-per-line layout.
  Another recension could give different verse lengths; any match it produced would be
  unreadable for the same reason.
- Test B counts length matches only; it says nothing about meaning.

## Résumé en français

La question Q43 (étude S115 du dépôt Codex) demande si une piste qui ne conserve que les
longueurs, ou qui choisit plusieurs conventions après coup, peut fournir une lecture.
Nous montrons que non, quantitativement. D'abord, l'unique correspondance de dix lignes
(f84v.23-32 contre les vers 441-450 de la bétoine) n'est pas statistiquement remarquable :
sous permutation des vers à l'intérieur des notices, on attend 0,1 à 0,3 correspondance de
ce type et on en observe une (p = 0,11 à 1,0). Ensuite, même en l'accordant : sur les 1 024
conventions d'orientation par ligne et toutes les segmentations de virgules compatibles, au
moins 10 formes répétées devraient se lire de deux façons différentes, dans ZL comme dans
IT ; aucune convention n'évite le conflit, alors qu'un chiffrement de substitution témoin
réussit 100 fois sur 100. La correspondance dépend en outre d'un choix de virgules (1 sur 8
dans ZL) et disparaît à douze lignes (0 sur 128). Ce qui manque n'est pas du texte mais un
témoin externe (seconde copie, glose datée, clé) : sans lui, toute convention assez souple
pour absorber les conflits cesse de prédire. Rien de plus ne peut être établi par le texte
seul.

## Reproduction

    cd wave19/q43
    python3 src/q43.py a     # Test A + controls
    python3 src/q43.py b     # Test B (200 permutations, seed 20261217)
    python3 src/q43.py c     # Test C
    # each stage updates data/q43_out.json; full run: python3 src/q43.py all

Inputs: ZL3b-n.txt and IT2a-n.txt from the shared read-only corpus
(/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/), Macer verses from
data/vers.tsv (fetched from the Codex repo). Python 3.14.4, numpy not required for these tests.

## Files

| file | role | sha256 (first 16) |
|---|---|---|
| PRE-REGISTRATION.md | rules fixed before results | - |
| src/q43.py | all code (A, controls, B, C) | - |
| data/q43_out.json | all computed numbers | - |
| data/vers.tsv | Macer verse index (fetched) | ccbb4145e1e00f3f |
| src/PISTES.md | S115 entry (fetched) | 30f5064afbd9bd51 |
| src/BILAN.md | S115 summary (fetched) | e6c5c74f0e7b3404 |
| src/RELECTURE.md | S115 manual review (fetched) | 2ca642a66ea8760d |
| src/RAPPORT.md | S115 report (fetched) | 6234665aeed4c86e |
| src/METHODS.md | S115 methods (fetched) | 98ba5477097299a8 |
| src/PROTOCOLE.md | S115 protocol (fetched) | 0dbefab8f9083f00 |
| src/TEMOIN.md | MS.458 witness register (fetched) | a5c476b685f92dda |
| src/BLANCS.md | comma bound supplement (fetched) | bd91f028705338ef |
| src/RESULTATS.csv | 46 result fingerprints (fetched) | 6beab3e8070a4ee4 |
| src/check115.py | S115 manual check (fetched) | 249a1d292fd26596 |
| src/blanks115.py | comma bound code (fetched) | 8d34ece1a805bf3b |
| src/collate115.py | transcription collation (fetched) | a4078f5c9158c9a0 |
| src/controls.py | recoded-edition control (fetched) | 2ada175eeb60df44 |
| src/copies.py | MS.458 copy test (fetched) | d08cc828f9a9d02d |
| data/resultats_05-espaces_ten.csv | f84v alignment (fetched) | f2e2b77cb7999af4 |
| data/resultats_05-espaces_witness.csv | f81r witnesses (fetched) | 7bd8c926bf9801c1 |
| data/resultats_04-manuscrit_limits.csv | scan sizes (fetched) | f0b69e8b8867fd8f |
| ZL3b-n.txt | shared corpus | bf5b6d4ac1e3a51b |
| IT2a-n.txt | shared corpus | 7f27a8b0feed8f6d |

Credit: Matevž Gačnik. Harness: OpenClaw; model: subq/subq-savant-1.4.
