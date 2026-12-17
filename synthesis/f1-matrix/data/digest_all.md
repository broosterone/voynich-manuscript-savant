
======================================================
FILE: wave10/p-hmm-gain/REPORT.md
# P HMM gain - REPORT
## 4. Results

## 9. Next test

1. **Fix the word-level estimator before using it:** re-run the pipeline with a fixed
   reference-style vocabulary (250) or stronger emission regularisation, and require the
   SYN_iid / SYN_bigram / SYN_hmm controls to pass at that configuration. If they pass,
   re-judge D2 on the word level.
2. **Separate line mixture from sequence grammar:** fit an explicit mixture-of-unigrams
   per line (or a line-level topic model) as a baseline. If it captures the +0.042
   shuffle residual, the HMM's word-level gain is line heterogeneity, not grammar.
3. **Page-held-out split:** hold out whole pages instead of lines, to remove same-page
   style leakage and measure generalisation to new pages.
4. **Widen the cipher family:** simple substitution, transposition and other verbose
   ciphers of the same Latin; find which reproduce the glyph-level high gain *and* the
   word-level bag structure.
5. **Inspect the HMM states** (Viterbi profiles) at the glyph level and compare the
   Voynich and Naibbe state inventories.


======================================================
FILE: wave10/p-mz-test/REPORT.md
# P MZ test - Montemurro-Zanette semantic information on the Voynich text and controls
## 5. Results

## 7. Next test

Calibrate I_MZ against generators that reproduce the Voynich's page-level
vocabulary turnover: a topic generator whose number of topics, per-topic
vocabulary and segment-size distribution are fitted to the Voynich's page
statistics. If such a language-free generator reaches I_MZ ~ 0.25, the metric
does not distinguish the Voynich from a topical pseudo-text and the "semantic"
reading of the gap collapses. If it cannot, the within-page clustering
becomes a genuine constraint for any generator to explain. A second check is
Currier A vs B separately against prose of the same size.


======================================================
FILE: wave10/q24-all-cuts/REPORT.md
# Q24 all cuts at f56r - REPORT
## 5. Results

## 8. Next test

Run the same exhaustive solver on all S139 border-compatible candidates (`bords_possibles.csv`, 60 rows), with the one-line shuffle null pre-registered and a shared Bonferroni; a copy gesture would need a minimal-slack assignment that beats the null. Second, extend the R2 model to arbitrary unit boundaries (pieces not restricted to whole-word ends) to cover the dictation reading where a space falls inside the copied unit.


======================================================
FILE: wave10/q38-stable-sign/REPORT.md
# Q38 - Stable sign value: does a repeated sign keep one value across words?
## 6. Results on the manuscript

P0 prose, EVA characters (permutation band and Markov maxima from 5 and 4
generated controls respectively):

| reading | tokens | cases | acc | base | skill | perm band | Markov2 max | Markov3 max | excess over best n-gram |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| ZL-P0 | 33 885 | 10 970 | 0.742 | 0.346 | **+0.396** | -0.003 .. +0.002 | +0.260 | +0.260 | **+0.136** |
| IT-P0 | 33 383 | 11 064 | 0.742 | 0.342 | **+0.401** | +0.002 .. +0.007 | +0.224 | +0.196 | **+0.177** |
| GC-P0 | 35 540 | 5 201 | 0.645 | 0.378 | **+0.267** | -0.006 .. -0.003 | +0.173 | +0.141 | **+0.094** |

Pre-registered gates:

- **G1: IDENTITY-POSITIVE.** ZL +0.396 >= +0.05, IT and GC also >= +0.05, none <= 0.
- **G2: above controls** for all three readings (excess >= +0.03).
- Interpretation band (>= +0.10): *language-like identity consistency* for all three.

The 2,1,1,1 census (P4) shows the same in his own example's terms. In ZL,
3 120 words have that profile and the repeated sign is `i` in 1 261 of them
(40 %), `e` in 919 (29 %), `o` in 513 (16 %); the top five carry 94 %. The
Torah gives 1 870 such words with ו 456, מ 373, ה 351, י 214, ב 117 (top five
81 %); the Kuzari gives ה 592, ו 540, מ 364, נ 279, י 235 (79 %). A per-word
permutation drops the top-five share to 0.26 (Torah) and 0.15-0.16 (ZL). So
"which sign repeats" is highly structured in the manuscript, not uniform.

## 9. Next test

1. Repeat with order-4 and order-5 Markov controls and a syllable/template
   generator fitted to the manuscript; if the excess survives, it is stronger.
2. Run the same predictor on known homophonic ciphers (e.g. Copiale or the
   Zodiac ciphers) to get an empirical ceiling for homophonic text.
3. Use the identity signal as a fingerprint: compare the per-sign repeat profiles
   of the Voynich with Hebrew and with its homophonic variants under a common
   alphabet size, instead of only aggregate skill.
4. Extend the census (P4) to every profile class and to GC's own unit
   decomposition, which is the only transcription with a published unit system.


======================================================
FILE: wave10/q41-rearrangement/REPORT.md
# Q41 · Can a free-rearrangement reading predict word correspondences without sign order or a post-hoc direction?
## 5. Results

## 6. Verdict against the pre-registered rules

- Power gate: **PASS** (Ana-1 Latin M: V = 0.998, precision = 0.986).
- Consistency gate: **FAIL**. ZL fails both clauses (p = 0.105, effect below the
  midpoint), GC does not replicate (p = 0.958, effect negative), IT passes its replication clause
  (p = 0.033) but with a small effect, only 45% of the way from RAND to SELF.
- Decision rule: negative. **Q41 is answered negatively for a key-free
  free-rearrangement reading on this corpus.**

The honest nuance: the requirement is not impossible in principle. In a real
anagram cipher the order-free prediction is as good as or better than the
order-using one. The manuscript just does not behave as if its multiset classes
were words: its anagram classes are dominated by single spellings, and their
members are no more contextually interchangeable than frequency- or
sign-overlap-matched non-anagrams. To make word correspondences, a
free-rearrangement reading needs an explicit key and a language model, and its
predictions must then be tested on text not used to choose them. Free
rearrangement alone predicts nothing that survives.

## 8. Next test

Give the reading a key: fit phi on one part of the text with an explicit
language model, using only order-free evidence, then predict word correspondences
on a held-out passage and score them against a plaintext-independent criterion
(e.g., next-word likelihood of the decoded text). The same test should first be
required to recover a planted anagram cipher and to abstain on Rand. Until such
a reading is specified and passes that held-out test, free rearrangement remains
a family of unfalsifiable readings.


======================================================
FILE: wave10/q57-multi-spelling/REPORT.md
# Q57 Multi-spelling repertoire - REPORT
## 3. Methods (summary; full plan in PRE-REGISTRATION.md)

**R** (exact source protocol): within each page, adjacent equal pairs divided by
the expected count under a uniform permutation of the page's words,
Expected = sum_w v_w(v_w-1)/n, counts aggregated before division. Voynich: 9,000
words per Currier language (page header `$L`), real pages. Other texts: 9,000
tokens cut into 150-token pages. Verified against the source's
`proof-by-example.json` ("aabab" -> 0.625, "aabcB" -> 2.5).

**Transformation families** (applied to LATIN-AUG; sensitivity on LATIN-CAE and
ITALIAN): splitting (random k = 2, 3, 5; frequency-ranked; context-dependent),
merging (edit-distance-1 components; random merges with the same component-size
profile; 4-letter stems), and a combination.

**Context interchangeability**: for edit-1 type pairs with both frequencies
>= 10, cosine of pooled neighbour-count profiles, compared with random type
pairs frequency-matched on **both** members' frequency deciles (2,000 draws).
Delta = median(observed) - median(null). The null was pre-registered as
matching only the rarer frequency; that version failed its own shuffle control
(ZL shuffled Delta = 0.066, Latin shuffled 0.093), so both-frequency matching
was adopted and the shuffle controls then collapsed to about 0 (ZL 0.001,
Latin -0.001). Both versions are reported below.

## 4. Results

## 7. Next test

Fit a **constrained multi-spelling model with held-out prediction**: allow each
Voynich word up to k spellings whose choice is a function of the local context
(previous glyph or word), fit k and the choice rule on 80% of the pages, and
predict the spelling of held-out occurrences. Compare held-out context
similarity and predicted-variance with the Timm generator, HOM-k Latin and
natural-language controls. A repertoire that predicts held-out spelling choices
better than these controls would be the first direct evidence for Q57; failure
would bound k.


======================================================
FILE: wave11/p-17-signature/REPORT.md
# P 17-signature - the 17-signature bench of PR #8, applied to ZL, IT and four controls
## Results

## Next test

1. Reproduce the exact exp16 Currier B protocol for all six corpora with
   authentic IVTFF breaks and paragraph ends (the validation already matches
   the published ZL_B values), then repeat with Currier A.
2. Replace the range rule with a proper two-sample test on line-block
   resamples (e.g. a permutation test of ZL vs each control with 1,000 block
   permutations), correcting for the 17 correlated signatures by reporting
   the full null distribution of the pass count instead of a per-signature
   threshold.
3. Add other verbose ciphers (Rugg, homophonic-nomenclator) and a stateful
   table generator to the control ensemble, since NAIBBE is the control that
   blocks 9 and TIMM the one that blocks 1-2.


======================================================
FILE: wave11/q10-block-regularity/REPORT.md
# Q10 - Block regularity: what survives the choice of cuts and units?
## Results

## Next test

Pre-register, before looking, a variance-ratio statistic (within-block variance of per-line
atom counts under the marks versus random cuts with the same block sizes) and run it on every
L0-delimited paragraph of the manuscript, with the v101 glyph count as a second unit. This
would test whether marks systematically delimit more uniform blocks than chance - a claim
that the present exact-equality statistic cannot support.


======================================================
FILE: wave11/q11-inscriptions/REPORT.md
# Q11 - Inscriptions of f75v / f76r and the text
## Results

All numbers are in `data/results.json`, `data/test_summary.csv` and
`data/per_inscription.csv`. Seeds are fixed (20261216).

| Test | ZL | IT | Threshold | Verdict |
|---|---|---|---|---|
| A1 sign = initial of next word | K = 1/9, p = 0.699 | K = 1/9, p = 0.710 | K >= 5 | negative |
| A2 acrostic LCSubstr | 4, p = 0.398 | 3, p = 0.980 | >= 6 | negative |
| B1 mean label match S | 3.300 (null 4.224), p = 1.000 | 3.450 (null 3.931), p = 0.9998 | p <= 0.01 | negative |
| B2 linked labels | 0/20 | 0/20 | >= 2 | negative |
| B3 exact recurrence | 2 (null 5.06), p = 0.981 | 2 (null 4.89), p = 0.976 | p <= 0.01 | negative |
| B4 local minus distant | -0.450 (null -0.503), p = 0.455 | -0.450 (null -0.742), p = 0.042 | p <= 0.01 | negative |
| A3 (descriptive) sign = initial of previous word | K = 2/9 | K = 2/9 | - | not significant |

Reading of the numbers:

- **A1.** The only match, in both transcriptions, is the sign `q` before the
  word `qotedshedy`: `q` is the most frequent initial of the page (113/560 =
  0.20), so one match is exactly what chance gives (expected 1.10). The nine
  signs are `sdqsolkrs`; the following words start `q q q c d s s c o` (ZL).
- **A2.** The best contiguous acrostic is 4 signs in ZL and 3 in IT; random
  permutations of the same sign multiset already reach 4 with probability 0.40.
- **B1/B2.** No label reaches the per-inscription linkage criterion. The highest
  S values are `qokal` and `qoted` (S = 5), both with Markov p > 0.37; in IT
  `olkchy` reaches S = 6 but p = 0.09. The 20 labels match the f75v text *less*
  than length-matched foreign labels do (3.30 vs 4.22 in ZL).
- **B3.** Only `qokal` and `dal` recur as whole words, fewer than the foreign
  control (null mean 5.06 in ZL). Both are among the most common words of the
  section, so their recurrence carries no specific link to this page.
- **B4.** There is no preference for the lines adjacent to the label block; the
  descriptive contrast is slightly negative in both transcriptions.

## Next test

1. Use the Yale IIIF images and the glyph-map coordinates to locate each label
   and each isolated sign physically, then test whether a label is nearer to a
   nymph or to a line of text than expected by layout alone.
2. Repeat the label-vs-text matching on all quire-M label pages with a larger
   foreign pool, to give B1 real power.
3. For f76r, test the nine signs against line-level properties (line length,
   number of words, first/last word length) rather than word initials.


======================================================
FILE: wave11/q27-candidate-rows/REPORT.md
# Q27 candidate rows - REPORT
## 5. Results

## 8. Next test

Pre-register a context-based row predictor: estimate, from IT alone, the slot-transition
likelihoods between a word and its neighbours (`S1->S2`, `S3->S5`), choose the row that
maximises the context likelihood, and validate it on the same ZL separator criterion with
the threshold fixed in advance and the evaluation tokens disjoint from any token used to
estimate the transitions. A second, stronger test would use a genuinely independent
grouping - a repeated label attached to the same drawing - to see whether recurrence
(Part D) can be triggered without circularity.


======================================================
FILE: wave11/th80-pen-threshold/REPORT.md
# TH80 - Pen threshold: can study 161's 80% bar be beaten, and is it calibrated?
## 4. Results

## 7. Next test

1. A shape-contrast detector that explicitly competes a fade-ramp model against a
   plain step (GLRT), pre-registered on a fresh photo set, not this one.
2. Repeat the pre-control on the other published pen samples (single-charge
   negatives, the bird-feather pair) so that the null is a real control document
   and not a nominal position.
3. Only if a detector shows both recovery and separation on modern ink, run the
   wave5 blind calligrapher pilot, which measures J on real dips and pauses.


======================================================
FILE: wave12/p-historical-nulls/REPORT.md
# P historical nulls - a hardened historical-corpus null suite
### 2.3 Deviations from the pre-registration (all before results)

1. **Latin Descartes -> Sallust.** PG 23306 (Meditationes) yields only
   17,373 words after its start marker, below N. Sallust (PG 7402) is the
   next qualifying Latin work.
2. **Czech Dalimil dropped.** The Wikisource page "Dalimil" is a modern
   novel about the chronicler, not the medieval chronicle (its text is
   19th-20th-century prose). It was discarded on inspection.
3. **No third Czech text.** The alternative Wikisource works are containers
   whose text sits in nested subpages (the travelogue index has two
   subpages totalling 2 tokens); fetching them would need many more
   requests against a heavily rate-limited API (HTTP 429). Czech therefore
   contributes 2 samples, not 3.

The suite consequently has 11 historical samples: 3 Latin, 3 Italian,
3 German, 2 Czech.

## 4. Results

## 7. Next tests

1. Line-faithful transcriptions of 14th-16th century Latin/Italian/German
   manuscripts (not modern editions) to remove the line-model caveat.
2. Match each historical text to the Voynich's Currier A/B and section
   proportions.
3. Extend the suite with cipher and generator texts scored by the same six
   statistics, to see whether any known generation process lands at the
   Voynich's (low h2, high within-line MI, low edge coupling) corner.
4. Add a third Czech text once the Wikisource API rate limit allows a
   batched, recursive fetch.


======================================================
FILE: wave12/p-position-key-retry/REPORT.md
# P position-key retry - REPORT
## 4. Results

## 6. Next test

Use a character bigram (or trigram) language model instead of a unigram, with held-out
cross-validation, and require the result to be invariant to the alphabet mapping. A real
position-dependent key should improve an independently trained language model on held-out
text; a mere position effect should not survive that test. Repeating the control on IT2a as
an independent transcription would check that any ZL effect is not transcription-specific.


======================================================
FILE: wave12/p-super-unicity/REPORT.md
# REPORT - P super-unicity
## Results

## Summary of pre-registered outcomes

| id | prediction | outcome |
|---|---|---|
| E1 | 6/6 calibration cases | 5/6 (C2 hand error, documented; post-hoc C2b verified) |
| E2a | Naibbe model L* = 2 | confirmed |
| E2b | >= 90 % unique at w = 6 | refuted (0 %) |
| E3a | feasibility rules | confirmed (3/3) |
| E3b | >= 90 % ambiguous, median >= 10 | refuted (57.8 %, median 2) |

## Next test

Extend the criterion from "consistent plaintext exists" to "consistent
plaintext passes a language model", i.e. compute for a Naibbe or generic
homophonic ciphertext the number of decodings that survive an n-gram filter of
Latin/Italian - that is the minimal bridge to `exp15`'s super-unicity
frontier. Second: run the same bounded check on IT and GC transcriptions and
on the Voynich words' segmentability under alternative verbose-cipher models
(Timm, Rugg) to see whether the 57.8 % ambiguity is Naibbe-specific.

---


======================================================
FILE: wave12/q17-optional-substitution/REPORT.md
# Q17 - Optional substitution: can the space identify the right counterpart?
## Results

Code: `src/q17lib.py`, `src/run_experiment.py`; numbers in `data/results_ZL.json`
and `data/results_IT.json`, tables in `data/summary.md`. Each corpus run takes
about 10 minutes.

## Next test

1. Repeat study 146's pixel measurement of the blank above each character on a
   larger set of Yale scans and re-run this identification with the pixel
   covariate; the text proxy and the pixels can then be compared directly.
2. Pre-register a two-gainer model (`p` and `f` gaining against `k`) with a
   held-out criterion, since the single-pair model is misspecified on the
   manuscript.
3. Apply the same procedure to an external witness with documented abbreviation
   substitutions (a Latin manuscript where expansions are known) to obtain a
   truly independent known witness.


======================================================
FILE: wave12/q22-repeated-dose/REPORT.md
# Q22 · A dose repeated several times in one preparation
## 4. Results

## 7. Next test

An **independent indication of where a dose starts** is still missing (the
conclusion of study 142). The most useful next step is a generative control of
the E2/E3 asymmetry: train character-level Markov models on non-pharmaceutical
Voynich text (and on the no-message generators of this project) and ask
whether they reproduce the observed left/right final-character concentration.
A residual pharma-specific excess would then justify a targeted test on the
high-repeat preparations (max repeat ≥ 8, 5 preparations in ZL) with a model-based
generator. Without such an independent anchor, further template searches in the
same starred paragraphs would only multiply ambiguous indicators.


======================================================
FILE: wave12/q65-palaeography/REPORT.md
# Q65 - Independent palaeography of the discriminating loci
## Results

## Next test

1. **Blind pilot (images).** Take 100 loci from the two dominant pairs (a/o,
   r/s) on the top candidate pages (f100r, f75r, f111r; IIIF ids in
   data/iiif_services.csv), obtain bounding boxes, prepare single-sign crops
   with matched controls, and have two palaeographers classify them blind.
   Score with Fisher exact as above. This is the only way to answer Q65 as
   literally stated.
2. **Cheap textual follow-up (no images).** v101 distinguishes several symbols
   that map predominantly to a vs o, and to r vs s. If those v101 distinctions
   are consistent across pages, the palaeographic question is already partly
   encoded in the transcription and can be tested on held-out pages without
   any image - a pre-registered test of whether the finer alphabet resolves
   exactly the loci where EVA transcribers disagree.


======================================================
FILE: wave13/q13-contact-indices/REPORT.md
# Q13 - Contact indices between leaves: can known marks be recovered first?
## 5. Results

## 7. Next test - exactly what is needed

1. **Annotated class-B references.** Ask Zandbergen/Pelling (or any conservator with the Beinecke files) for at least 10 documented transfer locations with folio and region coordinates, separated into class A and class B. Without coordinates, no recovery procedure can be validated.
2. **The right image data.** The available Yale IIIF set (213 images, standard flat colour light) shows pigment but cannot separate a surface deposit from designed paint. Needed: raking-light and UV-fluorescence captures of both sides of every leaf of quire 13 and of a control quire, registered at native resolution; plus the gutter position of each page. Multispectral capture would identify the blue pigment.
3. **A dating criterion.** Conservation records of the present binding, and any evidence of transfers on pairs that are not adjacent in the present binding. A transfer only counts for order reconstruction if it can be shown to predate the reordering.
4. **Then, and only then**, the eight contacts could be examined with the P3 requirement (q >= 0.5 at p <= 0.05 for the pairwise decision; q = 1 at p = 0.01 for a unique order).


======================================================
FILE: wave13/q14-stacking-marks/REPORT.md
# Q14 - Stacking marks - REPORT
## 9. Next test

Annotate the five F1 strips and their controls as specified in section 6, and look for a
trace on f25r, f22v and f21v before accepting the 24v-23v junction as a stacking witness.


======================================================
FILE: wave13/q15-quire-strokes/REPORT.md
# Q15 - Small strokes under quire marks 1 and 3: a separate geometric control
## 5. Results

## 7. Next test

To settle the layer question, the image data needed would be:

1. Wider native crops fully containing both strokes with margin (e.g. f7v around
   2042-2492 x 3480-3780; f8v around 2050-2600 x 3350-3720; the same for f23v/f24v),
   so the mechanical two-window rule can select the strokes themselves.
2. Raking-light photographs of the bottom edges with leaves lifted one by one, so
   each layer is photographed in isolation; the strokes can then be assigned
   physically rather than by correlation.
3. A human-annotated overlay marking each stroke in both views, to test the transform
   on the actual strokes instead of mechanically selected components.

Until then, no hypothesis about page order should use these strokes.


======================================================
FILE: wave13/q16-reclame-pair/REPORT.md
# Q16 - The reclame pair: can a repetition imposed by the book's manufacture be found?
## 4. Results

## 8. Next test

- Acquire UV/IR imaging of the 14 seam bottoms and repeat the S148 protocol blind: record any marginal group before opening the next quire's first page, then compare.
- If a marginal group is found, test it against the 3-gram sharing inventory: only 170 3-grams (ZL) are shared across pages at all, so a 3-word reclame would be identifiable by elimination.
- Text side: the same test can be rerun on a transcription that includes marginal notes, if one becomes available.


======================================================
FILE: wave13/q19-abstention-f115r/REPORT.md
# Q19 - Abstention on f115r and the two Davis sign expansions
### Results (`data/f115r.json`)

| test | boundary | LLR | p | max LLR (b) | p(max) |
|---|---:|---:|---:|---:|---:|
| ZL f115r | 12 | 17.73 | 0.059 | 31.79 (b=25) | 0.006 |
| ZL f115r | 18 | 20.87 | 0.023 | 31.79 (b=25) | 0.006 |
| IT f115r | 12 | 16.83 | 0.078 | 29.10 (b=25) | 0.013 |
| IT f115r | 18 | 20.32 | 0.027 | 29.10 (b=25) | 0.013 |
| control: 12 lines f115r + 12 lines of Currier-A f1r | 12 | 122.96 | 0.0005 | - | - |
| control: 12 lines f115r + 12 lines of Currier-B f31r | 12 | 29.19 | 0.0005 | - | - |

Reading. The boundary at 12 is **not** significant at 0.05; the boundary at 18
is nominally significant, but the strongest text change of the page is at
boundary 25, not 12 or 18. All three boundaries (13, 19 and 26 start
paragraphs) coincide with paragraph starts, so a change of paragraph or topic
explains them as well as a change of hand. The splice controls show that the
test does detect strong text changes; they do not show that it can detect a
subtle hand change of the same language and section.

### Conclusion for the abstention

Per the pre-registered rule (p(12) > 0.05, p(18) < 0.05), the result is a
**weak, confounded indication at boundary 18**, never a hand attribution. No
text-only or image-based evidence read here overrules study 144's abstention:
the hand of lines 13-18 remains undetermined.

### Results (`data/expansions.json`)

ZL, primary (mean per occurrence, page bootstrap):

| statistic | x | mean | 97.5% CI | n | pages |
|---|---|---:|---:|---:|---:|
| Δ_f | t | **-0.6469** | [-0.7384, -0.5515] | 353 | 138 |
| Δ_p | k | **-0.6345** | [-0.6877, -0.5771] | 1368 | 194 |
| Δ_t (negative control) | t | -0.5138 | [-0.5515, -0.4741] | 5201 | 203 |
| Δ_k (negative control) | k | -0.6763 | [-0.7264, -0.6174] | 8907 | 203 |
| Δ_te (positive control) | t | +0.4466 | [+0.3608, +0.5425] | 1211 | 141 |
| Δ_ke (positive control) | k | +0.4585 | [+0.4094, +0.5060] | 3172 | 174 |

IT replication: Δ_f = -0.6529 [-0.7496, -0.5541], n = 391; Δ_p = -0.6908
[-0.7436, -0.6386], n = 1412; Δ_te = +0.5020 [+0.4085, +0.5980];
Δ_ke = +0.5118 [+0.4496, +0.5724]; Δ_t = -0.5183; Δ_k = -0.6565.

The null references in ZL span -2.114 (`q`) to -0.121 (`s`); f and p sit
inside that single-sign range, while te and ke are the only positive values.
The estimated effect for f is close to the effect for t, and the one for p is
close to the one for k.

## Next test

- Extend the out-of-neighbourhood prediction to word-final position and to
  line position, with an order-5 interpolated model, on ZL and IT, and
  pre-register the same decision rule.
- For f115r: repeat the image measurement with the Yale scans and a hand
  classifier that passes its control before any attribution, keeping the
  abstention until then.


======================================================
FILE: wave13/q23-fragment-table/REPORT.md
# Q23 - Fragment table: what would restore a plaintext?
## 5. Results

## 6. Pre-registered outcomes

| ID | Statement | Outcome |
|---|---|---|
| H1 | Latin recovery from `phi1` <= 20% | **Supported**: 10.4% open, 19.4% seen |
| H2 | Context keeps recovery <= 50% | **Supported**: 9.9% / 18.5% |
| H3 | >= 25% of lines ambiguous with the Codex table; 0 with a prefix-free table; call recovery unchanged | **First clause refuted** (0%), other two supported; the table is uniquely decipherable |
| H4 | Voynich mean class size >= Latin | **Supported**: 2,644 >= 582 |
| H5 | `phi1+phi2` leaves >= 50% tokens multi-type and recovery <= 60% | **Supported**: 94.8% multi-type, 26.9% recovery (mean 63.7 competing types per token) |

Controls: `phi0` gives 100% on seen types (the literal 100% over all tokens is refuted: 53.7%, because 46.7% of held-out tokens are unseen types - an OOV effect, not a channel effect). `phirand` gives 3.8% against a 3.92% most-frequent baseline (within 1 point), and no context gain over the previous-word-only model (3.3% vs 3.9%). A shuffled-word control leaves unigram recovery unchanged (10.9%) and gives no context gain either (8.9% vs 10.9%).

## 10. Next test

Pre-registered follow-up: train a long-context (>= 5-gram) language model on the Latin control, feed it the call sequence of held-out text, and compare its exact recovery with the bigram ceiling. If it stays far below 90%, the dictation recipe is non-invertible without external anchors; if it crosses 90%, the required model size becomes the operational answer to Q23. A second test would apply the same protocol to a genuinely bilingual control (encode one language, decode with a model of another) to measure how much aligned side information is worth.


======================================================
FILE: wave14/q05-ring-order/REPORT.md
# Q05 - Ring order: can a new rule discriminate on independent information and reject decoys built with the same connections?
## 4. Results

### 4.4 Verdict against the pre-registered criteria

| Rule | P1 discrimination | P2 decoys | P3 positive | Overall |
|---|---|---|---|---|
| R0 | pass | **fail** (D1) | pass | fail (reference) |
| R1 | pass | **fail** (D1) | pass | fail |
| R2 | **fail** (ZL joined) | **fail** (D1) | pass | fail |
| R3 | **fail** | **fail** | **fail** | fail |

**No rule passes.** R1 is the closest: it orients the rings in every variant and passes the positive controls, D2 and D3, but its fabricated-suite count (341/347/314/314) is outside the pre-registered 450-550 band. It does not follow the decoy: it prefers the reverse direction in 599-660 of 1000 cases. That is not evidence of validity either - on message-free material it makes a confident arbitrary choice - and the band was two-sided on purpose. A single pass would in any case have been provisional.

## 7. Next test

An external prediction: obtain a second copy of a ring text, an unambiguous gloss, or a historically documented reading method (Q06), and test whether it ranks ring orders that our statistics cannot. A cheaper step is to extend the ring sample to other circular texts (other hands, other sections) and to re-run R1 with the q-touching junctions removed, as S159 did, to see whether its 31-37 wins survive without the q asymmetry.


======================================================
FILE: wave14/q28-anticipation/REPORT.md
# Q28 · Earlier anticipation than final position, and the reading value
## Results

**Reproduction (control i).** 941 strata match every cell of `middle_strata.csv`; all 21 rows of `positions.csv` match; the S135 bound values at k = 1 and k = 2 match `summary.csv` on all three readings (scores, gain, closure, p). An independent traversal (`src/verify_q28.py`: lines read backwards, character-scanner field split) reproduces 667 IT/ZL strata, 1126 common targets and 89 boundary disagreements. Exhaustive control: 461 tables and 1650 exact tails checked; all pass.

**A. Anticipation-depth curve** (`data/window.csv`; S_0 = −53.00 IT, −54.03 ZL, −25.54 same):

| k | closure IT | closure ZL | closure same | p_k IT | p_k ZL | p_k same |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 11.7 % | 28.8 % | 24.4 % | 7.3e−9 | 7.7e−7 | 6.0e−4 |
| 2 | 42.2 % | 74.6 % | 58.0 % | 1.1e−4 | 0.0448 | 0.0369 |
| 3 | 77.5 % | 100 % | 100 % | 0.0765 | 0.897 | 0.727 |
| 4 | 100 % | 100 % | 100 % | 0.842 | 0.99999 | 0.992 |

k50 = 3 / 2 / 2 and k90 = k100 = 4 / 3 / 3 for IT / ZL / same. The window covers 29.5 % (IT), 46.0 % (ZL), 40.0 % (same) of targets at k = 3, and 41.3 / 58.3 / 52.0 % at k = 4; median target distance is 5 / 4 / 4. Decision A: *sufficient* = true on all readings; *not excluded* from k = 2 (ZL, same) and k = 3 (IT); *unbounded in practice* = false (k90 below the median distance).

**B. Localization** (`data/classes.csv`; effect = S_c/W_c in points, Holm p over C1/C2/C3):

| class | IT effect (p_Holm) | ZL effect (p_Holm) | same effect (p_Holm) |
|---|---:|---:|---:|
| C1 = d1 | −25.0 (0.70) | −18.4 (0.10) | −29.6 (0.44) |
| C2 = d2 | −5.8 (0.70) | −11.5 (0.09) | +13.2 (0.98) |
| C3 = d≥3 | **−18.2 (2.3e−10)** | **−17.9 (4.1e−8)** | **−15.1 (4.1e−4)** |

Descriptive fine classes (left-tail p, not Holm-corrected): d3-4 −21.5 / −23.1 / −20.3 (7.6e−4 / 8.0e−5 / 0.015); d5-8 −16.1 / −13.8 / −8.7 (6.0e−5 / 0.0023 / 0.086); d≥9 −15.1 / −11.6 / −14.6 (0.030 / 0.275 / 0.281). Decision B: *refuted as sufficient* on all three readings. The far class cannot be a by-product of edge shortening: shortening at distance < 3 does not alter the C3 table at all (its margins are class-local), and in a global-margins view it would bias C3 *upwards*, not downwards.

**C. Start-distance placebo.** The near-start class is not significant in any reading (−15.2, p_Holm 0.029; −15.5, 0.024; −10.1, 0.20), while the far-from-start class is in IT and ZL. No symmetric positional effect: `positional_placebo` = false.

**D. Edge concentration of short forms** (`data/permutation.csv`). At distance ≤ 2, short `dy` counts are 100 vs 95th percentile 99 in IT (p = 0.039), 182 vs 175 in ZL (p = 0.003), 91 vs 92 in `same` (p = 0.128); at distance 1 no reading exceeds chance (p = 0.27, 0.17, 0.15). Decision D: *present* by the two-of-three rule, but absent on the strict intersection and at distance 1.

**Synthetic controls (iii).** E: mean closure 0.984, mean S_far −0.09. P: mean closure 0.263, mean S_far −50.3 (negative in 100 % of runs). M: 0.484. N: S_0 negative in 46.4 % of runs. All within the coded pass criteria. One deviation must be stated: the pre-registration asked for f(2) = 1.00 in ≥ 95 % of runs in E; because f is capped at 1 and the pre-shortening association is itself random, only 92.1 % of runs reach f ≥ 0.95, and the share at exactly 1.00 is lower. This is a criterion-design miss, not a failure of the bound (E − P = 0.72).

## Next test

1. **Image check (would need data):** verify the `e` vs `ee` transcription of the 1126 common targets on the Beinecke IIIF scans (`manifest.json` in the shared folder) and measure the actual blank before each target. A shortening story predicts short forms in physically narrow places; the text-only test could not see space. Needed: IIIF image tiles, word bounding boxes or an annotated sample, and a reader able to inspect the images.
2. **Semantic anchor:** an aligned gloss, a known-plaintext passage, or a value hypothesis for `ee` that predicts a contrast outside these sixteen forms (e.g., a following-field distribution fixed in advance) without being tuned on this table.
3. **Third reading:** map GC2a (v101) onto the EVA forms and repeat the class analysis as an independent transcription.


======================================================
FILE: wave14/q29-descender-controls/REPORT.md
# Q29 - Descender controls: independent manual landmarks and orientation
## Results

## Next test

A visual pass with the materials already prepared: two annotators independently mark, on the 18 gridded crops (extended to all 51), the orientation side of the final `n` and the two landmarks (foot, top-left of the return), blind to masks and to each other. Then apply the pre-registered criteria (coverage >= 80 %, agreement <= 8 px >= 80 %, Spearman >= 0.70, robustness <= 5 px). If they pass, re-run the exact measure with mirrored frames for left-oriented labels and test whether orientation-aware anchoring recovers the truth. Separately, replicate Study D on held-out pages to see whether the aiin/ain span difference survives page and hand.


======================================================
FILE: wave14/q32/REPORT.md
# Q32 - A true absence control and an independent boundary annotation for EVA-free glyph spotting (study S131)
## Results

## Next test

Pre-register an abstention threshold on the existing detector scores and evaluate it on (i) Omniglot unique pages and (ii) a new synthetic negative set with dense near-duplicates and parchment-like background. Separately, annotate 100 lines twice, blind, and measure inter-annotator boundary agreement; only if that agreement is high can the annotation be used to arbitrate the 27% ZL/IT disagreement.


======================================================
FILE: wave14/q48/REPORT.md
# Q48 · Two compatible tables, two lengths for one f68r1 inscription
## 4. Results

## 8. Next test

1. Obtain an independent palaeographic record of the written forms in the four f68r loci (ligature or not, stroke order), without giving the reader the candidate tables.
2. Test whether any language model with a verified alphabet and independently established plaintext can read the 11 uniquely segmented groups (e.g. `otys`, `ochory`, `darall`) - if a reading exists, it must be consistent with those fixed cuts.
3. Extend M0 to a mixed star + prose sample with one table, and to suffix-free codes with the `o` boundary argument made explicit.


======================================================
FILE: wave14/q51/REPORT.md
# Q51 - Spaces: junction-test sensitivity and complete series vs post-hoc stops
## 4. Results

## 7. Next test

Pre-register a junction test with an explicit **power target**: >=80% detection of a 10%
split rate at p <= 0.01, with a positive control that can actually produce attestations in
ordinary matched text. Concretely: use all five transcriptions to require boundary agreement,
extend the context beyond one group on each side, and calibrate on injected splits drawn only
from words attested on >=2 bifolia (the current pool dilutes the signal). In parallel, have an
independent annotator verify the 229 matched interruptions on the scans before any further
interpretation.


======================================================
FILE: wave15/q01-quill-trial/REPORT.md
# Q01 - Quill-gesture trial: what can be closed, what needs the bench
### 5.6 Verdict on the pre-registered predictions

| ID | Prediction | Outcome |
|---|---|---|
| P1 | control reproduces X3 (±0.01) | **pass** (0.05975; 0.16875) |
| P2 | loading z = 0: N* = 1 | **pass** |
| P3 | gesture tip-only z = 0.0319, sigma 0.082: BER(50) > 0.05 | **fail** (BER = 0.0494) |
| P4 | gesture equilibrated z = 0: N* ≤ 20 | **pass** (N* = 1) |
| P5 | descriptive overlap | min 1.2×10⁻⁷, far below 0.01 |

P3's failure is a boundary case, not a reversal: at the neighbouring z = 0.0569 the predicted failure of pooling is confirmed exactly (BER 0.5). The qualitative conclusion stands: pooling rescues the tip-only case only where the tip states already differ, and there a single well-chosen event would too.

## 8. Next test

The minimal decisive bench, in order (all pre-registered above; ESSAI.md is the base):

1. **Bench, one pen, repeated independent preparations.** Randomised order: immediate continuation, very brief lift, rests of 5, 10 and 15 s, a real 5 s refill; rotation-only and approach-to-the-well-without-wetting controls. Measure deposit by mass. Predictions: single reserve without evolution → no effect of rest; linear exchange → a common ratio < 1 across rest durations, same crossover distance for all positive durations; true addition → a complete drain returns more liquid. Q01-A adds: record the tip state during the lift, and do not attempt to infer loading from the deposit shape alone.
2. **Nib rotation and retouch arms.** Full-resolution width and pressure measurement, with the film as ground truth; no deposit-based inference.
3. **Human pilot** (D5 protocol) only if step 1 passes its positive controls: 8 calligraphers, 2 development + 6 validation, 72 dips, E1 = 20/72, writer gate 4/6.

The decision rule is in D5 Section 19 (classes A-D). Q01 stays open until at least step 1 is executed; no further text analysis can change that.


======================================================
FILE: wave15/q02-pause-without-ink/REPORT.md
# Q02 - Pause without added ink: what can be settled without a real quill
## 4. Results

## 5. Verdict on Q02

**Q02 cannot be closed from text, and this is not a limitation of effort but of kind: it asks for measured absolute charges and deposits on a real quill with controlled contact and angle.** No text, and no existing Voynich image, contains those measurements.

What is now established instead (all pre-registered and passing):

1. **The exact signature a bench must test:** proportionality of profiles across durations with ratio (1 - exp(-lambda T)); for T = 5/10/15 s the sharp 4:6:7 amplitude prediction; a duration-independent crossing; and flat duration dependence (1,1,1) for any dip. These turn ESSAI's informal predictions into numbers with tolerances.
2. **The discriminating design:** three durations plus a mass channel. The multi-duration shape test separates pause from dip at zero error even at pessimistic D5 noise, where a single profile errs 6-10%; the mass channel separates them by conservation alone.
3. **The precision requirements:** per-bin deposit error <= 12% at 5 s (jointly 30%), and a mass-channel SD <= 1.1 nL to resolve the smallest non-trivial dip, <= 9.2 nL for the largest dip that a single profile confuses with a pause.

What is missing is physical, and no further text-only work can supply it:

- a real quill and ink, with p and lambda **measured** (they decide the crossing position, the amplitude, and the dip-loading verdict);
- the dip-loading model (how ink splits between tip and upper compartment on dipping) - X3 showed the whole identifiability verdict flips between equilibrated and tip-only dips;
- controlled contact, angle, speed and evaporation, which a historical page never provides;
- an absolute mass/volume channel independent of grey level (the only assumption-free discriminator);
- a saturation calibration of ink darkness against deposited volume.

Images cannot substitute: on a page the gain, speed and pause locations are unknown, the effect is at or below scan noise, and X3's late-window AUC for the inversion itself is <= 0.68.

## 6. The bench this specifies (pre-registered summary)

Reserved quills and supports; charge verified before each stroke; durations 5/10/15 s lifted without ink contact, random order, plus short-lift and true-dip controls; fixed trajectory, speed, pressure, angle; volume measured independently of grey level; mass of the pen before and after each rest. Decision rules: exchange if amplitude ratios match 4:6:7 (and 1:1:1 is rejected) with zero mass change; refill if the mass rises by the added amount; single reserve if all durations coincide. The full tolerance analysis is in section 4.

## 8. Next test

The physical bench is the only next step, and it is pre-registered here: measure paired rests of 5, 10 and 15 s without ink contact against controlled dips on the same quill, with a mass channel, and test the 4:6:7 ratio and the flat-dip prediction. A second, independent next step on the manuscript side is the X1/BORNE bound (a sufficient condition on total deposited volume versus capacity that does not depend on the speed history); it does not touch Q02's attribution problem.


======================================================
FILE: wave15/q06-general-requirement/REPORT.md
# REPORT.md - Q06 general requirement
## Results

## Next test

None on the text. The only tests that could advance Q06 are external: (1) blind,
independent annotation of the 41 ring boundaries and readings on the Yale images, with
the direction rule frozen; (2) the filmed quill/ink trial of X1/X3 on comparable
material; (3) a documentary search for a second copy or a dated, aligned gloss. Each
needs images, the physical object, or an archive - not another statistic on the same
pages.


======================================================
FILE: wave15/q07-contemporary-witness/REPORT.md
# REPORT - Q07 contemporary witness
## Results (numbers)

**Witness count.** 23 elements inventoried; 14 pass the attachment criterion (a). Of these, **1** is
dated T0/T1 strictly (f116v), **9** under generous dating (undated marks given their earliest plausible
date). Intention propositions occur **3** times in the whole inventory: the Marci letter (V13,
second-hand), and two modern catalogue records (V21, V22, second-hand). First-hand intention
propositions: **0**.

**W\* count: 0 strict, 0 generous.** No element of the known record is at once attached, dated to the
manuscript's own century and first-hand about its intention. The classification therefore closes Q07
negatively for the known data: **such a witness is not obtainable from the record as it stands.**

**Horizon (D2).** Radiocarbon bounds 1404-1438.

| Anchor | Year | Years after the vellum |
|---|---:|---:|
| Earliest datable attached 17th-c. mark (Tepenec ex libris) | 1608 | 170-204 |
| First attested contact with the volume (Baresch's lost letter) | 1637 | 199-233 |
| First surviving document (Baresch to Kircher, APUG 557 f. 353) | 1639 | 201-235 |

Even taking the latest vellum date and the earliest document, **two centuries** separate manufacture
from the first attached testimony.

**What each near-miss establishes.**

- **f116v (V02)** is the closest thing to a contemporary attached witness: a 15th-century German Gothic
  hand (Pal.Germ.647, 1445-1460 as parallel; RZ suggests 1430-1450), probably the original scribe's
  (voynich.nu, via A3). Its content, audited in A3, is a bilingual magical pastiche - German function
  words (*so*, *nim*, *mich*) around pseudo-Latin vocables (*michiton oladabas*, *fix marix mocix vix*,
  *portas*) - not a colophon, dedication, signature or statement about the book. It fails criterion (c).
- **The Marci letter (V13, MS 408A)** is the only attached document with an origin proposition - Rudolf II
  bought the book for 600 ducats - but it is dated 1665/1666 (T3) and the story is second-hand: Marci
  relays what he heard through Raphael Mnišovský (d. 1644). It fails (b) and (d).
- **Baresch (V16)** does not testify about the makers either. His 1639 letter argues that the content is
  valuable *because* so much effort went into hiding it; LECTURE_353V shows this is the owner's inference,
  and it can arise even if the makers intended nothing of the kind.
- **The 16th-century foliation (V11)** is an attached mark attributed (A/S) to John Dee; it paginates the
  book but says nothing about its intention. Arthur Dee's quoted "booke containing nothing butt
  Hieroglyphicks" (V23) is a reader's failure report, not an origin testimony, and its identification
  with MS 408 is speculative (S), so it fails the identification criterion.
- **The Tepenec ex libris (V09/V10)** is the earliest datable attached mark after the marginalia (1608-1622,
  D) and proves ownership only.

**What is missing, exactly.**

- *Documents:* no 15th- or early-16th-century document naming or describing the volume is known. The three
  named inventories of the later chain (Widemann library, Tepenec estate, Baresch library) are all still
  missing - **0 of 3** found (A1/A4). A1 records a 247-year documentary silence, 1665-1912.
- *Physical evidence:* the erased undertext at f1r (the Tepenec signature is recoverable under UV, the
  Beinecke says), the "remains of early paper pastedowns" recorded by Beinecke, any flyleaf or binding
  fragment, and the erased marks ZL calls extraneous writing. These require UV/multispectral imaging and
  ink analysis, not text processing.
- *Dossier items:* the "essais" Marci says he sent with the book, Baresch's 1637 partial copy, the 1639
  sample lines and the 1640 note are all unlocated (prague-rome). They are 17th-century readership
  documents; even recovered they could not witness the original intention, only early attempts.

## Next test

The tests are pre-registered in PRE-REGISTRATION.md; neither is executable here.

1. **W2 - document candidate (archival).** If any 15th-century document is ever proposed, apply the
   identification criterion first (shelf mark/possession chain or distinctive details), then grade D/A/S,
   then W\*. Decision: W\* satisfied -> Q07 closes positively; identified but later or not about
   intention -> Q07 unchanged; not identified -> reject without reading its implications. Positive
   control: the Marci letter must classify as second-hand T3. Negative control: f116v must classify as
   attached T0 without intention. Decoy: Arthur Dee's note must fail identification.
2. **W3 - physical examination (imaging).** UV/multispectral imaging of f1r's erased areas and of the
   early paper pastedowns, with the Tepenec signature as positive control and a blank parchment area as
   negative control. Outcome table fixed in advance: datable intention proposition -> Q07 positive; only
   names/numbers -> no change; nothing recoverable -> documented negative for that surface.

Neither test can be replaced by more statistics on the Voynich text: the decisive information is
archival or physical.

======================================================
FILE: wave15/q52/REPORT.md
# Q52 · f106r.45 initials, the key-free sheet, and what a new key must state
## 4. Results

## 7. Next test

1. Get two external readers (human, or AI with declared training sources and a bifolio split) to fill the V sheet without browsing the repository; score with `score.py` (`--submitted`). This closes the "external evaluation" clause as far as a single sheet can.
2. For f106r.45 itself: a paleographic reading of w3 on the Yale IIIF crop, blind to editions, with the D criterion; report F, D, G separately and keep abstentions. This is the only test that can close the initials question.
3. If both readers cannot resolve it, the remaining route is a new physical image; no further text analysis is expected to add information.

======================================================
FILE: wave15/q54/REPORT.md
# Q54 - Other word cuts: can a more powerful design test whole-word and three-piece segmentation?
## 5. Results

## 8. Next test

Pre-registered for a future wave with the Codex multi-author LM: rebuild the three-piece witness until it passes the 80 % gate, then apply the both-conditions rule to ZL and IT. For the whole-word cut, no text-only test is pre-registered, because the audit shows it cannot reach the gate; a crib-based test would be the next admissible design.

# Design B needs data/solverWork: solveur.cpp compiled, latin.bin from latin_lm_source.txt

======================================================
FILE: wave16/q08/REPORT.md
# Q08 - Line-final comparison (S155): how weak an effect could still hide?
## 4. Results

### 4.6 What we established instead

The descriptive cross-line resemblance is real but is not a line-order signal. S155's
marginal audit gives, after paragraph correction, 155 matches for 136.6 expected in ZL
(ratio 1.13) and 158 for 137.5 in IT (1.15) under a page-level shuffle of endings. Once
whole lines are kept intact, the excess drops to 2.3-3.5% (p = 0.40 / 0.32). The difference
is the line-final register that our B6 measured strongly (Cramer V = 0.1127, NMI = 0.0117)
and that H1 showed is not packing mechanics: line-final and line-initial positions have
their own word-shape preferences, which the page shuffle confounds with adjacency. Under a
whole-line permutation there is no additional coupling between consecutive lines.

## 5. Verdict on Q08

**Not closed positively; closed as a track.** The pre-registered rule applies: T3 does not
exclude w = 1.25 (bounds 1.29-1.32) and T4 needs k >= 2 (2.6-2.8). The result is sharper
than a generic "underpowered": the excluded region (w > ~1.3) and the 80%-power region
(w > ~1.4-1.5) barely overlap, so the whole remaining window w in (1, 1.3] is invisible to
this test. Exact agreement with S155 rules out implementation error as the cause.

**Exactly what is missing:** 2-3 times more text with the same scribal conventions (a
second comparable manuscript), or an external prediction that fixes the rule in advance.
Neither can be obtained from this manuscript.

**Why no further progress from text alone:** the only remaining moves would be a new
statistic, another final length, another split or another page selection on the same
pages - precisely what the S155 stop rule forbids. Our power analysis shows that any such
re-tuning could only chase w <= 1.3, where even the original design has under 50% power.

## 7. Next test

None can be run on this text. The question would reopen only with an independent corpus of
the same kind (2-3 manuscript equivalents) or with an externally documented prediction of
which lines should couple, tested on held-out pages. Until then the S155 stop stands.


======================================================
FILE: wave16/q09/REPORT.md
# REPORT - Q09: which information would justify a restart?
## Results

### 1. Three-level alignment test (`data/results.json`)

Match fractions are medians over 100 replicates; the random-mapping level is 1/20 = 0.05.

| setting | condition | in-sample match | held-out match | P(p_L1 < 0.01) | P(p_L2 < 0.05) | P(p_L3 < 0.05) |
|---|---|---:|---:|---:|---:|---:|
| delta = 30 (primary) | null: real Voynich | 0.318 | 0.250 | **1.00** | 0.05 | 0.04 |
| | null: shuffled | 0.320 | 0.240 | **1.00** | 0.02 | 0.00 |
| | true: substitution | 1.000 | 0.967 | 1.00 | 0.99 | **0.93** |
| delta = 0 (robustness) | null: real Voynich | 0.223 | 0.107 | **1.00** | 0.03 | 0.02 |
| | null: shuffled | 0.222 | 0.107 | **1.00** | 0.05 | 0.04 |
| | true: substitution | 1.000 | 0.993 | 1.00 | 1.00 | **1.00** |

- **P1 (pre-registered: naive L1 passes on nulls in >= 95 %) is met**: p_L1 is at its floor
  (0.005) in 100/100 replicates of both nulls, in both settings. An exhibited alignment
  with a fitted mapping is therefore satisfied by a gloss attached to unrelated text.
- **P2 and P3 are met**: L2 and L3 are calibrated (2-5 % and 0-4 % at the 0.05 level).
  Median p_L3 on the nulls is 0.44 and 0.63 (delta 30), 0.58 and 0.54 (delta 0).
- **P4 (p_L3 < 0.01 in >= 90 % of the positive control) failed (0 %) - by construction**:
  with 99 permutations the smallest attainable p is 1/100 = 0.01, so the strict threshold
  `p < 0.01` can never be reached. At the attainable level `p <= 0.01` the positive
  control passes in 92 % (delta 30) and 100 % (delta 0) of replicates. We report the
  failure as pre-registered and do not change the threshold.
- **P5 (descriptive)**: the in-sample match on the real Voynich equals the shuffled one
  (0.318 vs 0.320; 0.223 vs 0.222): the "demonstration" is explained by unigram frequency
  matching alone, with no manuscript-specific structure. The raw held-out match in the
  nulls (0.25 at delta 30) is far above 0.05 because the fitted mapping transfers frequency
  information - which is exactly why only the permutation-calibrated p, and never the raw
  held-out percentage, is a valid criterion.

### 2. Power of a frozen-rule reader (`data/results.json`, `power_table`)

Smallest number of predictions `m` reaching 80 % power (dash: no `m <= 40`):

| chance p0 | alpha | q = 0.5 | q = 0.6 | q = 0.7 | q = 0.8 | q = 0.9 |
|---|---:|---:|---:|---:|---:|---:|
| 1/2 | 0.01 | - | - | - | 27 | 14 |
| 1/2 | 0.0005 | - | - | - | - | 22 |
| 1/4 | 0.01 | 39 | 19 | 13 | 9 | 6 |
| 1/4 | 0.0005 | - | 34 | 19 | 14 | 8 |
| 1/26 | 0.01 | 8 | 4 | 4 | 3 | 3 |
| 1/26 | 0.0005 | 10 | 8 | 7 | 4 | 4 |

A binary prediction ("hidden element is X or not") needs about 27 trials even at 80 %
accuracy, and a 70 %-accurate binary reader is not demonstrable within 40 predictions.
Fine-grained predictions (1 of 26 signs) need only 4-10. This is the quantitative content
of "predicts hidden elements": the predictions must be numerous or fine-grained, and
pre-registered.

## Next test

Apply the acceptance gate to the next reader candidate rather than to the manuscript: a
written prediction set (elements, alternatives, chance level), a key frozen before
scoring, the binomial threshold from the table, explicit decoy witnesses and an
abstention rule. The natural first candidate is the mapped-sign-factorisation attack
announced by C2, calibrated on Naibbe with the same held-out split.


======================================================
FILE: wave16/q12/REPORT.md
# Q12 - Can the scribe's reserved space be predicted from the line above?
## Results

Code: `src/q12lib.py`, `src/count_sites.py`, `src/analyze.py`, `src/calibrate.py`,
`src/secondary.py`; numbers in `data/results.json`, `data/calibration.json`,
`data/secondary.json`.

## Next test

If the question is pursued further, the informative next step is a 2-D collision model
using the per-letter y extents (ascender of L against descender of L-1) on the
owner-traced subset, or a high-resolution scan check of the 78v.25/26 spacing itself.
Otherwise Q12 can be marked closed negatively for the planned-alignment mechanism.


======================================================
FILE: wave16/q18/REPORT.md
# Q18 - Space above a first line: does the `p f` choice follow the moving end of the previous paragraph?
## Results

## Next test

Use the Yale IIIF scans to measure, on quires outside 20, the horizontal
distance from each `k t p f` site to the upper ink end and the vertical
clearance; predict the `p f` class from the measured geometry before opening
the letters. Separately, redo an abbreviation test on `p f` conditioned on the
space zone, or on a form set disjoint from the space test.


======================================================
FILE: wave16/q20/REPORT.md
# Q20 - Closing the circle-presence association and the line-level hand check
## Methods (summary; full detail in PRE-REGISTRATION.md)

**T1.** A word is "present in sign s" if it occurs in the circular text of any
panel of s. Primary model: presence in both editions (joint strict); secondary:
each edition alone. At the identity assignment we count candidate words per
role and the exact number of complete AT tables (injective assignments, via
partition Mobius inversion). We then enumerate all **2! x 8! = 80 640**
reallocations of sign inventories (names swapped among the two double signs
AR, TA and among the eight single signs) and count those that still admit a
system of distinct representatives (SDR). Controls: the exclusive variant (a
word must appear in exactly the required signs), the 5! local permutation of
the five f72 signs, and 200 random role-set tables of the same sizes evaluated
on 500 sampled reallocations.

**T2.** Per-line features (13): character-bigram conditional entropy, mean word
length, TTR, and the fractions of the 10 most frequent 2-character suffixes.
Leave-one-page-out nearest-neighbour tests; the null permutes `$H` labels
across pages (500 permutations). Pre-chosen folio: f72r (three panels, 10 usable
lines, all `$H=4`).

## Results

## Verdict on Q20

- **Circle-presence association: CLOSED.** Independently of the Codex study,
  and with a different extraction, the AT table survives in 84.6 % of all sign
  reallocations - no better than an arbitrary table of the same sizes (median
  93.2 %) - and the exclusive version is impossible. The T_fle role is filled
  by `oteos`, a word present in 9/10 signs. The association carries essentially
  no information about sign meaning. Reopening would require what the source
  study itself names: an **external constraint on the function and placement**
  of the text (a documented correspondence that predicts positions or
  contexts, not mere presence), or a passage whose content is independently
  known.
- **Line-level hand verification: NOT CLOSED from text.** Text lines do carry
  hand-linked signal in this corpus (0.675 vs 0.326 within a language), but the
  specific question - attributing lines of one folio to different hands - is
  undecidable from the transcription alone: f72r has only 10 usable lines, the
  pre-registered threshold is unattainable (1.0), and hand labels are confounded
  with language and section. **What is missing:** line-resolved images with an
  independent palaeographic annotation (or a folio with >= 30 lines to give the
  text test any power). This is precisely the "separate graphical verification"
  the source asks for; it cannot be done with text statistics.

## Next test

1. T1 is closed; only an external constraint (documented sign-function system
   with positional predictions) would justify reopening.
2. T2: repeat the line-level pipeline on a folio with at least 30 lines (e.g.
   a pharmaceutical folio), stratify the hand-4 comparison by line count, and
   request an independent palaeographic annotation of f72r's 10 lines as the
   graphical verification the source study asks for.


======================================================
FILE: wave17/q21-retry/REPORT.md
# Q21 retry - the eight repeated weights and the Voynich zodiac notices
## 4. Results

Summary of [data/h1h2_zodiac.csv](data/h1h2_zodiac.csv), 12 pages x 3 editions:

| Test | ZL3b | IT2a | GC2a |
|---|---:|---:|---:|
| H1 pages with a hit | 0/12 | 0/12 | 0/12 |
| H2 pages with a hit | 0/12 | 0/12 | 0/12 |

**H1 is not merely negative, it is non-instantiable.** The most frequent strict group of a page is at most 7 in IT (f70v2, `ar`), 6 (f72r1, `aiin`), 5 (f72r3 `aiin`, f73r `ar`), and at most 4 in ZL and GC. Under the looser plain reading the maximum is still 7 (IT f70v2, GC f70v2). No unit reaches eight occurrences on any zodiac page, so the eight-dose constraint cannot even be formed there. [data/h3.json](data/h3.json)

**H2 is a genuine negative, not a vacuous one.** Each page had 10-17 candidate X strokes, so solutions were possible. Real text: 0 hits on all 36 pages. Shuffled text (499 within-line shuffles per page, [data/shuffles_zodiac.csv](data/shuffles_zodiac.csv)): 216/5988 hits in ZL (max 133/499 on f72v3, 26.7%), 131/5988 in IT (max 50/499 on f73r), 0 in GC. The real zodiac text thus sits at the bottom of the shuffle distribution everywhere; the nested indicator is satisfied by shuffled text far more often than by the manuscript's zodiac notices. As in study 142's diagnostic, this indicator is ambiguous rather than probative.

**H3**: `lot` does not occur anywhere in ZL, IT or GC - neither as a whole group, nor as the ending of any group (verified by independent grep). No amount+unit pair exists, so no weight can be read from a manual link.


======================================================
FILE: wave17/q25/REPORT.md
# Q25 - f41v pending; a vocabulary associated with figures
### Primary results (9,999 permutations, seed 20261217, within-page null)

| transcription | statistic | observed | p |
|---|---|---:|---:|
| ZL | A whole-label correct | 382 | 0.9441 |
| ZL | B token MI (bits) | 1.871 | 0.7115 |
| ZL | C cross-page affix pairs | 17,265 | 0.1468 |
| IT | A whole-label correct | 385 | 0.9161 |
| IT | B token MI (bits) | 1.848 | 0.3647 |
| IT | C cross-page affix pairs | 16,328 | 0.2854 |

The pre-registered claim threshold is p < 0.0167 in both transcriptions
(0.05/3 per transcription). Nothing is close; every one-sided p-value is
above 0.14 in the primary runs.

## Verdict on Q25

**f41v clause: closed as non-blocking.** The audit shows that keeping f41v
pending is correct but that no rating of f41v can bring study 138 to its
pre-registered minima: the missing item is at least three more subdivided-
leaf faces with readable tops, not f41v's top. A fresh blinded rating is the
only way to score f41v itself and must be pre-registered separately.

**Vocabulary clause: not identifiable with the current label data; Q25
stays open.** The strongest tests on the full label inventory show no
association, and the power analysis bounds what could have been seen. What
is missing, precisely: (i) repeated label forms attached to repeated
instances of the same figure type - the 719 labels are 622 distinct texts,
48 star labels are 48 words, 18 container labels are all different; (ii)
pages where star or zodiac labels co-occur with another figure category, to
separate vocabulary from page style; (iii) a figure taxonomy finer than the
layout qualifiers (two different plants are both Lf); (iv) an external
semantic anchor - a gloss or a name of known value - even for one label;
(v) more secure label-to-figure attachments. A vocabulary associated with
imagined figures remains possible; nothing here refutes it.


======================================================
FILE: wave17/q26/REPORT.md
# Q26 - Attributing a concept to a row: verifying recurrence where the same thing is designated
## 4. Results


======================================================
FILE: wave17/q30/REPORT.md
# Q30 - Does the directed-assembly test evaluate more complex programs?
## Results

All values are in `data/summary.csv` and `data/results_*.json`; Z threshold
2.326; net rate per 1000 opportunities.

| Condition | Program | Detected | Median Z | Median net rate |
|---|---|---:|---:|---:|
| NEG | none (base) | 0/20 | -0.57 | -0.44 |
| SPLICE-10 | two-source, same row, adjacent, exact, 10% | **20/20** | 5.87 | +13.35 |
| SPLICE-2 | as above, 2% | **20/20** | 3.11 | +2.89 |
| SPLICE-0.5 | as above, 0.5% | 0/20 | 0.50 | +0.42 |
| SPLICE-EDIT20 | 10%, 20% per-char edits | **20/20** | 4.14 | +4.04 |
| SPLICE-EDIT50 | 10%, 50% per-char edits | 0/20 | 0.32 | +0.23 |
| SPLICE-FARPAIR | second donor 2-4 words away | 0/20 | -1.36 | -1.18 |
| SPLICE-TWOLINE | donors in two different rows | 0/20 | -0.01 | -0.01 |
| WHOLEWORD-10 | single donor copied whole | 0/20 | -0.30 | -0.24 |
| TIMM as-is | timm_schinner caricature | 0/20 | -0.07 | -0.02 |
| TIMM + SPLICE-10 | measurement check | **20/20** | 5.67 | +12.16 |
| SCHWARTZ as-is | Schwartz procedure | 0/20 | -0.76 | -0.64 |
| SCHWARTZ + SPLICE-10 | measurement check | **20/20** | 5.52 | +11.77 |
| LFCUT as-is | line-filling packing | 0/20 | 0.34 | +0.32 |
| LFCUT + SPLICE-10 | measurement check | **20/20** | 5.27 | +12.43 |

Implementation check: reversing the line order of a SPLICE-10 corpus gives
Z = -5.797870130897672 against Z = +5.797870130897673, |sum| = 8.9e-16
(`data/impl_check.json`).


======================================================
FILE: wave17/q31/REPORT.md
# Q31 · Why `ee` and `dy` co-occur less than expected
## Results

## Verdict

Pre-registered decisions: R replicated; H **do not explain**; S **do not explain**; L1 **refuted as a smooth preference**. By the pre-registered rule, Q31 is **CLOSED-NOT-EXPLAINED-BY-MECHANICS**: the association is a form-specific correspondence, not an artifact of available space, hand habits or a smooth length preference, and no value hypothesis is implied.

Caveat, stated in the report: kappa(7) rests on 7 events and may mix a different morpheme class, so the refutation covers the constant-curvature model only. A non-smooth length preference is not excluded. What is missing to fully close the length component: an independent measurement of the scribe's length preference (or a semantics-independent way to separate length from morphology), and variety A data (144 targets, one informative stratum, no statement possible).


======================================================
FILE: wave17/q33/REPORT.md
# Q33 - A rule that treats line ends and predicts elsewhere the reading of ambiguous signs
## Results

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


======================================================
FILE: wave18/q34/REPORT.md
# Q34 - Independently verifiable grouping rules for inflections - REPORT
## 4. Methods (summary)

Full definitions in `PRE-REGISTRATION.md`; code in `src/q34_analysis.py`.

- **Grouping rules** (surface form only): `suf1`, `suf2` (primary), `suf3` (last 1/2/3
  characters), `stem2` (word minus last two characters), `pref2` (first two characters),
  `edit1` (connected components of the edit-distance-1 graph), `suf2-short` (suffix on words
  of at most 8 characters). 12 most frequent classes + OTHER (K = 13), as in our G2 wave.
- **Coverage**: a face is covered by two disjoint axis lists if it contains a member of each
  list; in the wild version an unreadable place can repair at most one axis and at most two
  places are used (S129's protocol). **M22** is the maximum over all 2+2 lists (post-hoc choice
  allowed, exactly as S129 allows it); M11 and M33 are the one-class and three-class analogues
  ("combined notation", "several inflections").
- **Null**: random partition of the same word inventory into 13 blocks with the same block-size
  profile, 200 draws; p = (1 + #{null >= observed})/201.
- **Held-out protocol**: best lists on the 45 fit faces, coverage measured on the 50 check
  faces; null by 199 constant-rank redistributions of words across the 95 faces.
- **Post-hoc robustness** (not pre-registered, labelled as such): frequency-stratified null
  (words permuted among blocks only within frequency strata, preserving each block's token
  mass), and a coarseness sweep K = 6...50.

## 5. Results

## 6. Decision outcomes (pre-registered rules)

- **H-escape empty** (every rule M22 < 48): **rejected** - every rule covers >= 63.
- **H-non-specific** (reaches 48 but p > 0.01 or check p > 0.01): **confirmed for every rule** -
  all rules except stem2 have size-matched p > 0.01; stem2 fails held-out prediction
  (p >= 0.71) and the frequency-stratified null (p >= 0.085).
- **H-specific** (p <= 0.01 and check p <= 0.01): **not confirmed for any rule**.

## 7. What we established instead, what is missing, and why text alone cannot progress

**Established.** (i) S129's escape hatches, operationalized as class groupings, are formally
open but evidentially empty: any grouping of K = 13-50 classes covers most faces, exactly like a
random grouping of the same granularity. (ii) The only in-sample specific rule (shared-prefix
stems) is explained by token frequency and does not predict held-out faces. (iii) The
held-out protocol of S129 gives no predictive positive for any grouping rule. (iv) M11 and
M33 ("combined notation", "several inflections") are even more saturated.

**Missing.** An external anchor that fixes the grouping before interpretation: a known-language
lexicon or paradigm inventory, a datable aligned gloss, a parallel text, or an accepted
decipherment whose grouped forms are then checked on passages not used to build it. S129's own
protocol says it explicitly: a predictive positive would demonstrate a recurring construction,
but *"une équivalence de sens requiert une preuve extérieure"*.

**Why no further progress from text alone.** A text-internal rule can only use distributional
regularities, and these are matched by non-morphological sources: a homophone repertoire
produces perfectly interchangeable "variants" (our Q57 wave measured context interchangeability
of near-variant pairs at 0.050 in ZL and 0.055 in IT, at the level of a calibrated
multi-spelling control, well above Latin/Italian 0.006-0.013); a template generator reproduces
suffix-class grammar (our G2 wave: the suffix transition matrix is indistinguishable from Latin
and Italian prose, while the battery is saturated and non-specific); and any
partition can be chosen post hoc. Conversely, a grouping fine enough to retain the test's power
(K near the word count) is the word-level test that S129 already refuted. There is no
intermediate granularity where the grouping both passes and is falsifiable, and no
text-internal statistic can separate "inflection" from "homophony" or "template" because all
three produce contextually interchangeable forms.

## 10. Conclusion

Q34 cannot be closed by exhibiting an independently verifiable grouping rule: no text-internal
rule of the tested families is specific, predictive and stable at once, and the S129 escape
hatches are only "open" at a granularity where the test has no power. It is closed as a
negative methodological result: any reading that supposes inflections must bring an external
anchor that fixes its grouping, otherwise the grouping is not distinguishable from an arbitrary
post-hoc partition. Files: `PRE-REGISTRATION.md`, `src/q34_analysis.py`,
`src/q34_sweep.py`, `src/q34_strat_null.py`, `src/q34_Kcurve_approx.py`, data in `data/`
(`q34_results.json`, `q34_summary_M22.csv`, `q34_predictive.csv`, `q34_sweep.json`,
`q34_strat_null.json`, `q34_K50_exact.json`, `q34_Kcurve.json`), S129 sources in `src/codex_*`.

======================================================
FILE: wave18/q35/REPORT.md
# Q35 - Stroke grouping and the escape clauses of study 128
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


======================================================
FILE: wave18/q36/REPORT.md
# Q36 - The S127 hypothesis: can its constraints be stated and tested without the language?
## Results

## Verdict on Q36

**Yes, the constraints can be stated, and the decisive one can be tested without knowing the language - and it refutes the hypothesis family.**

- C1 is rejected for ZL, IT and GC (three of three statistics each), while the exact H output passes calibration.
- C2a is rejected: H requires the bag channel to have the plaintext's dependence (>= 0.44 bits for every language tested, 0.75 for bagged Hebrew itself); the manuscript's bag has 0.038 (ZL) and 0.025 (IT), and even its *surface* is only 0.046. The closest attested language is 12 times above. This argument uses neither the key, nor the uniform-shuffle assumption, nor the number of homophones: it holds for every variant of "within-word rearrangement with 1-2 spellings per letter on the file's words".
- C2b survives (ZL z = 0.9) but has little power; C3 and C4 cannot be tested from text alone without external data.
- The uniform-shuffle mechanism is additionally rejected by the position-uniformity test (74 vs calibration 1.03).


======================================================
FILE: wave18/q37/REPORT.md
# Q37 - Letters of known value from non-parallel texts, verified without tuning on the sequence
## Results

## Verdict on Q37

- **Repo state**: open. **Our status after this wave**: partial, documented negative
  for the manuscript - the protocol's requirements are quantified, the missing piece
  is identified (external known-value letters), and no text-only route to it exists.
- What would reopen it: an external anchor (a datable gloss, a bilingual, a named
  alphabet, or an illustrated model identified on external evidence) giving verified
  values for on the order of half or more of the signs, plus an acceptance criterion
  that beats LM score.


======================================================
FILE: wave18/q39/REPORT.md
# Q39 - Separating the length effect from sign repetition, per transcription - REPORT
## Results

### 3. Verdicts, by the pre-registered rules

| reading | LENGTH-DOMINATED (d_L >= d_W) | equal-length label |
|---|---|---|
| RK-raw | yes | REPETITION-SURVIVES (rank 1) |
| RK-clear | yes | REPETITION-SURVIVES (rank 1) |
| ZL-char | yes | REPETITION-SURVIVES (rank 1) |
| ZL-unit | yes (0.02030 vs 0.01962) | AMBIGUOUS (rank 39) |
| IT-char | yes | REPETITION-SURVIVES (rank 1) |
| IT-unit | yes (0.02022 vs 0.01746) | AMBIGUOUS (rank 36) |
| GC-v101 | yes | REPETITION-SURVIVES (rank 9) |

- **TRANSCRIPTION-SENSITIVE**: equal-length ranks span 1 to 39 (range 38 > 20).
- **Overall: PARTIAL** - not every reading is REPETITION-WEAK (so length does not
  fully explain the Hebrew affinity) and not every reading is
  REPETITION-SURVIVES (so it does not survive everywhere either).

The decisive fact is the split inside the table: the *same manuscript text*
read in characters keeps Hebrew at rank 1 (ZL, IT) or 9 (GC), while merging
composite EVA units - a pure spelling convention, ch, sh, ee as one sign -
pushes Hebrew to rank 36-39. The residual is not a property of the manuscript
that a transcription settles; it is a property of the unit convention.


======================================================
FILE: wave18/q40/REPORT.md
# Q40 - Marks on the lines and reserved elements

======================================================
FILE: wave19/q42/REPORT.md
# Q42 - The exact 2016 Hebrew entry and anagram-free prediction - REPORT
## Conclusion

Q42 is **closed negatively for the prediction requirement** and **answered for
the 2016 entry**: the entry is identified, the discrepancy is one letter plus a
mirrored presentation, and the letter is best explained as a correction, not
as a second reading. A one-letter correction does not produce a predictive
key, as the Codex study anticipated and as the pre-registered test confirms.


======================================================
FILE: wave19/q43/REPORT.md
# Q43 - A lengths-only lead cannot become a reading (S115)
## Results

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


======================================================
FILE: wave19/q44/REPORT.md
# REPORT - Q44: intercalary cycle or regular spacing in the red centres of f103r
## 5. Results

## 9. Next test (pre-registered form)

If a source gives a second, phase-bearing copy of the row (a different red subset on a page of the
same quire, or a dated computus table tied to the manuscript), test continuation with the T5
machinery before any interpretation. If multispectral imaging becomes available, test whether the
red centres were applied in one pass separate from the star ink; a negative result would weaken the
deliberate-calendar reading, a positive one would not fix the phase.


======================================================
FILE: wave19/q45/REPORT.md
# REPORT - Q45 independent reading
## Results (numbers)

## Next test

The pre-registered **Y2 protocol** (`PRE-REGISTRATION.md`), not runnable here: it requires a candidate
reading. If one is proposed, freeze its rule on D0, predict a named passage, score it, and check
abstention on decoys; the S101 anonymous-alphabet passages are the positive control and shuffled text
the negative one. The external routes X1/X4-X7 are not replaced by more statistics on the Voynich text:
the decisive information is archival or physical.


======================================================
FILE: wave19/q46/REPORT.md
# REPORT - Q46: restart conditions after the S101 stop
## Results


======================================================
FILE: wave19/q47/REPORT.md
# Q47 - Restart conditions after the S89 stop: a triage audit
## 3. Results

## 6. Verdict

Q47 is **closed negatively for the current record**: C1, C2 and C3 are all NOT MET, none is
UNDECIDABLE, and each missing piece is named above. The S89 stop remains justified. A
restart would require one of the three conditions to turn MET, which cannot happen through
further analysis of the Voynich text alone.


======================================================
FILE: wave1/a1-anchors/REPORT.md
# REPORT.md - A1 anchors: documentary chain of the Voynich manuscript
## Results (numbers)

- **Eight hand-offs** of the MS were assessed: **3 directly documented** (Marci->Kircher 1665;
  Collegio Romano collection->1912 sale; sale->Voynich), **2 attested by inference** (Baresch->Marci;
  Kircher->Collegio Romano), **2 purely speculative** (Rudolf->Tepenec; Tepenec->Baresch), and **1 with a
  documented transaction but speculative manuscript identity** (Widemann->Rudolf, 1599).
- **The three inventories: 0 of 3 found.** No Widemann catalogue, no Tepenec book list, no Baresch library
  list is known.
- Widemann: of 126 book transactions of Rudolf II extracted from c. 6900 archival entries, exactly **1**
  matches the Marci letter's price (500 thaler = 600 fl, March 1599). The transport entry describes only
  "a barrel with all sorts of rare books". **7 codices** from Widemann's c. 1000-volume library have been
  identified by his hand (5 in Leiden, 1 Strahov, 1 ÖNB).
- Tepenec: **8 books** with his ex libris are known (including MS 408, number 19), with numbers up to 40,
  which implies a catalogue. His testament survives (Národní archiv, Jesuitica XLVI 4) but contains **no
  book list**; his estate proceedings were searched in HHStA and Vienna and are presumed destroyed in the
  19th century.
- Baresch: **1** surviving letter (APUG 557 fol. 353) and **0** library inventories; the bequest to Marci is
  known only from Marci's printed sentence of 1662.
- The MS itself is not directly mentioned anywhere between **1665 and 1912 - a 247-year silence**.
- The 1912 sale: c. **280 MSS + 30 printed books** went to the Vatican; Voynich took c. **30 MSS**.
- Correction of the popular story: the collection was stored at **Villa Torlonia, Castel Gandolfo**, not
  Villa Mondragone, Frascati (Potenza 2022, via Zandbergen). The Mondragone story goes back to Hans Kraus
  (1962), 30 years after Voynich's death.

## Next test

Highest-value, falsifiable next step: order scans of **FHKA Gedenkbuch Österreichische Reihe 159,
fol. 429r-429v** and **Gedenkbuch 481, fol. 117v-118r** (Vienna), which copy Rudolf's order about the
Widemann books.

Pre-registered decision rule:
- If the entries enumerate titles and include a cipher book / a codex matching MS 408, the Widemann link
  moves from S to A (or D if the MS is described unmistakably).
- If they enumerate all titles and none can be the MS, the Widemann hypothesis is **refuted**.
- If they repeat only "books" without titles, the link stays S and no further archival work on it is
  justified.

Secondary tests: match the APUG 3289 sale list against De Ricci's list of Voynich manuscripts; request any
Baresch/Marci estate inventory from the Prague court records; request the Tepenec testament scan for a
possible book list.

======================================================
FILE: wave1/b1-corpus/REPORT.md
# B1 corpus: normalized ZL/IT token dataset and transcription disagreement analysis
## Results

## Next test

1. Adjudicate f67v2, f72v3 and the top-10 pages against the high-resolution scans on the NAS to separate transcription noise from genuine uncertainty.
2. Build an EVA-EVA-T glyph equivalence table and rerun agreement on the mapped alphabet; the drop in disagreement would quantify how much is convention.
3. Map the v101 alphabet to EVA and add GC as a third transcription, then report three-way consensus tokens per line.

======================================================
FILE: wave1/b2-zodiac/REPORT.md
# B2 - Zodiac section (f70v2-f73v): month labels, token recurrence and positional correspondence
## 4. Results

## 6. Next test

1. Read the month words from the high-resolution scans (NAS) and register their
   exact positions on each diagram; then test whether the nymph label nearest a
   month word belongs to a shared token family across diagrams.
2. With all 12 month-word positions known, run a Mantel test of label-set
   similarity against zodiac adjacency over all 66 diagram pairs (more power than
   the two pre-registered pairs).
3. Use the non-zodiac astronomical pages (f67r-f69v) as a control corpus for the
   T1 recurrence statistic.


======================================================
FILE: wave1/c1-naibbe/REPORT.md
# C1 Naibbe: obtaining the specification and a verified implementation
## Results

## Next test

Implement the CV/VC reuse extensions from `naibbe_cv_vc_reuse.py` and check
whether the full Pliny published ciphertext then decrypts to 100%; in
parallel, compare full EVA n-gram and word-length distributions (and the
author's PCA pipeline) between my Caesar ciphertext and VM sections rather
than only H1/H2.


======================================================
FILE: wave1/d1-imaging/REPORT.md
# D1 imaging - inventory of imaging material for Beinecke MS 408
## Results

## Next test

1. On a machine with bandwidth, download `Processed_Images` (1.58 GB) and check whether the f1r marginal alphabets are legible enough to reproduce Davis's transcription independently; compare with the IIIF visible-light image of f1r as a control.
2. Register the ten MSI pages against their IIIF counterparts to measure geometric alignment before any multispectral/visible comparison.
3. Compare the seven missing original TIFFs with IIIF-generated TIFFs (resolution, bit depth) to see whether the generated version is an adequate substitute.
4. Ask the Beinecke for the Rosettes MSI file and for a bulk full-resolution download option; if refused, document the reason.

======================================================
FILE: wave1/e2-lit/REPORT.md
# E2 literature - REPORT
## Results

- Sources: arXiv 22 entries (11 in window); Crossref 98 unique Voynich-titled records, 45 dated 2024+, merged into 30 distinct works after de-duplication and exclusions; VEILLE contributed 4 further items; Google News RSS 53 press items in window (2024: 11, 2025: 3, 2026: 39).
- Inventory: 14 peer-reviewed/book/review items (A1-A14), 27 preprint/report items (B1-B27), 3 community GitHub analyses (C1-C3), 7 press clusters (D1-D7), plus 3 background decipherment methods.
- Independent replication: 0 full replications; 1 partial (Greshko's Naibbe cipher - blind attacks failed up to 20k units in Frostbyrne, while this project's solver read Naibbe text at 96% without tables given 41k letters of fitting); 1 underlying-observation replication (Currier A/B via Parisel, original observation 1976).
- Convergent findings: no support for 1-1 letter substitution; calibrated tests cannot separate two-key ciphers from the Timm-Schinner copying model; a structured copying/pastiche generator is the strongest current account; no generator reproduces the edge-glyph coupling, the within-line word dependency, or the hapax-rich vocabulary.
- Divergent/unresolved: natural language is neither excluded nor supported; a two-key nomenclator with heavy miscopying survives for Arabic/Hebrew only; binding order is challenged by Layfield & Davis.

## Next test

Take the two strongest residual anomalies - edge-glyph coupling and within-line end-to-start word dependency - and test them on the shared transcriptions (ZL3b, IT2a, GC2a) against the Frostbyrne/Tessio22 controls, with a pre-registered power analysis against the Timm-Schinner and Naibbe generators. If both survive a hardened null, they are the best available discriminator between cipher, generator and language.

======================================================
FILE: wave20/q49/REPORT.md
# REPORT - Q49: the reopening gate for stopped leads
## Results

## Verdict

**Q49 is CLOSED as a decision criterion** (the status of Q46 and Q47, "addressed as a
criterion"):

1. The three conditions form a well-defined, minimal gate: the three are pairwise
   independent (A2), and the 12 Dec and 15 Dec formulations are the same gate (A1).
2. On the current record, none of the three leads stopped on 12 Dec satisfies it: all three
   fail R1 and R2, L2 also fails R3. The gate keeps them stopped, and the positive and
   negative controls behave as required (A4).
3. **What is missing, and why no further progress is possible from text alone.** R1 excludes
   by definition any reanalysis of the same pages, which is all a text-only study can produce:
   the missing pieces are a third admissible occurrence (L1), a dense-signal or otherwise
   more sensitive junction design (L2), and a specialist reading or another photograph (L3).
   R3 can only be satisfied where a positive control of the relevant effect class exists - for
   the junction test it does not below a 10 % cut rate. R2 is the only condition that text
   analysis can still improve, and it is not satisfied by any of the three leads. The
   framework therefore answers Q49 completely as a criterion, and the remaining work is
   external by construction: new observations, not new statistics on the same pages. This
   matches E4's conclusion (external witnesses, control corpora and mechanism challenges are
   the bottleneck) and Q47's (restart conditions reduce to one external-information gate).


======================================================
FILE: wave20/q50/REPORT.md
# Q50 - A third admissible occurrence of `okchdy`
## Results

## Next test

If the block is to be attacked, it should not be by looking for more
`okchdy`: (1) register the Placa folio frame to the Yale IIIF scan,
localize the two Rosette `L0` labels, and compare their neighbourhoods
with a matched set of other Rosette labels - descriptive only, since
the IT concordance (A3) can never be satisfied for a page IT omits; or
(2) switch to a label family with enough specimens for a within-panel
design (`otedy` has four L* occurrences in the 60 windows but
inconsistent motifs). Both require images, not text.


======================================================
FILE: wave20/q53/REPORT.md
# Q53 - Message-or-generator test in Italian and other languages

======================================================
FILE: wave20/q56/REPORT.md
# Q56 · Free paths between pages and context-dependent abbreviations
## 4. Results

## 5. Verdict on Q56

| Clause | Verdict | Basis |
|---|---|---|
| Unit ("the unit to move differs from the grouped sign") | **Closed** | A2: written order wins for standard graphemes in ZL and IT, with 22/22 calibration. |
| Context-dependent abbreviations ("rules that change from line to line" / context expansion) | **Closed up to order 2** | A3: written order wins under an order-2 model; order-2 gain 0.195 bits, below Latin's 0.420. Context dependence beyond order 2 is not excluded (Section 6). |
| Free paths between pages | **Not decidable from text alone** | Paragraphs are page-bounded (1 mid-paragraph page boundary in 207 pages); the interleave estimator has no power on Voynich-like text (demonstrated by a synthetic control). |
| Line-varying rules | **Not decidable in principle from text alone** | Post-hoc inflation measured; arbitrary per-line permutations are unfalsifiable. |

Q56 is therefore **closed for the unit clause and for context up to order 2**, and **closed as not
decidable from text alone** for page paths and line-varying rules. It is not closed in the sense of a
positive answer about a free path; no data available in text can give one.

## 8. Next test

1. **Reopen only with an external anchor:** a page-ordered witness (quire/bifolio structure from the
   material record, or a source text), which would let page paths be tested against something other than
   the text itself.
2. A **word-level or paragraph-level** model of page boundaries, trained on paragraph starts, to test
   whether page-first paragraphs differ from mid-page paragraphs (a layout question, not a path question).
3. For abbreviations: calibrate order-2/3 gains on a Latin manuscript **with scribal abbreviations and a
   known expansion**, then compare - this needs an external corpus, not more Voynich text.


======================================================
FILE: wave20/q58/REPORT.md
# REPORT - Q58: content without order, and text without message
## Next test

None for these two classes: they are closed as unidentifiable from text. The remaining
text-side programme is the family-relative one already running (C7/F0): test more
restricted generator families, each with its own pre-registered profile. Anything that
could actually separate codebook from fabrication must come from outside the text.


======================================================
FILE: wave20/q59/REPORT.md
# Q59 - Green share and drawing size against words
## Results

## Verdict

**Q59 is closed for the two named traits: no link found.** With the same method and sample as the Codex blue/red study, neither the green share nor the drawing size of a herbal page is announced by a word, a word start or a word end beyond chance: no p reaches 0.025 in both permutation families in ZL in any of the six tests, all global gains are negative, and the IT top units/words differ from ZL. The exact replication of the original blue/red results validates the pipeline. The result does not extend to root, leaf or flower *shapes*, which need judgement on the image, nor to the meaning of any word. A link weaker than the power table would still be invisible.


======================================================
FILE: wave21/q60/REPORT.md
# Q60 - Label-object association: a different design
## Methods (summary; full detail in PRE-REGISTRATION.md)

- **D1**: token similarity = Jaccard of character-bigram sets (with `^`/`$`
  boundaries). Statistic Delta = mean similarity of same-kind pairs minus
  different-kind pairs, pooled over the contrast's pages. Null: kinds shuffled within
  page, 10,000 permutations, seed 20261217, one-sided.
- **D2**: per held-out page, add-0.5-smoothed character-bigram models per kind trained
  on the other pages; each token ranked among the 6 kinds; normalised rank
  r = (rank-1)/5; T = mean r (smaller is better). Null: kinds shuffled within page,
  10,000 permutations, one-sided.
- **Claim rule**: p < 0.025 in both ZL and IT. Otherwise suggestive (p < 0.05 in one
  transcription) or nothing.

## Results


======================================================
FILE: wave21/q61/REPORT.md
# Q61 - Zodiac: label form vs ring of its figure, and figure stance
## 4. Results

## 6. Verdict on Q61

- **Clause A (label form vs ring): closed, negative.** No form-unit link in two transcriptions; the sole ring-linked feature is label length, which text cannot attribute to content or layout. The Codex conclusion replicates.
- **Clause B (figure stance): remains open and cannot be closed from text alone.** Stance is a drawing property; the gap is data (images, independent readers, mixed pages), not method.

Proposed status in the map: keep Q61 "partial", with clause A answered and clause B explicitly data-blocked.


======================================================
FILE: wave21/q62/REPORT.md
# Q62 - Whole-set re-read before another gesture (fabrication procedure)

======================================================
FILE: wave21/q63/REPORT.md
# Q63 - Joint segmentation of signs, spaces, abbreviations and phonetic units
## Verdict by layer

1. **Spaces - best determined.** Witnesses agree on 93.4% of boundaries; the layer is recoverable
   from the corpus's own lexicon better than Latin/Italian; its transition signature matches natural
   language. Residual ambiguity: 3-7% of boundaries plus strength differences, and 22.1% of
   character-identical lines segmented differently.
2. **Signs - conventional, not derivable.** EVA's inventory is a transcription convention. BPE at
   the sign scale recovers only 55% standard glyphs, and no character is deterministic (E4b), so
   statistics cannot decide which multi-character codes are single signs.
3. **Abbreviations - not identifiable from text.** Split statistics have no power (E4), no
   deterministic components exist (E4b), and the Codex null-sign / two-letter tests already excluded
   some families. A brevigraph inventory needs palaeographic or external evidence.
4. **Phonetic units - not testable from text alone.** No sign-sound correspondence can be verified
   without an external anchor; E5 only shows the space layer is compatible with linguistic
   boundaries.


======================================================
FILE: wave21/q64/REPORT.md
# Q64 - Resource scaling after calibration: larger lexicons, other languages, abbreviation models, bigger budgets
## Results

Held-out split, identical metrics and evaluator as C2:

| ID | token acc | char acc | LM score | atoms |
|---|---|---|---|---|
| R1 replicate | 0.0355 | 0.2278 | -30,580 | 315 |
| R2 big budget | **0.0620** | 0.2382 | -30,423 | 315 |
| R3 oracle LM | 0.0215 | 0.2306 | -29,543 | 315 |
| R4 oracle + big | 0.0537 | 0.2397 | -29,248 | 315 |
| R5 merges 600 | 0.0168 | 0.2286 | -27,171 | 612 |
| P1 oracle mapping (control) | **0.7111** | 0.7825 | - | 315 |

R1 reproduces the published C2 metrics exactly (0.035485, 0.227793), so the
pipeline is deterministic.

## What we established instead

1. Resource scaling of the kind Q64 lists (6.4x search budget, 2x atom
   inventory, an oracle in-domain lexicon, and the combination) moves held-out
   token accuracy at most to 0.062, against a 0.60 bar; the plateau in
   character accuracy shows the mapping bottleneck is untouched.
2. The calibration pipeline has power for the token metric (oracle mapping
   0.711) but not for the char metric at 0.80 (ceiling 0.783).
3. Maximising the LM score selects worse decipherments, so "more data / a
   better LM" can make the result look better by likelihood while being worse
   in accuracy.

# R2: --restarts 8 --rounds 12
# R3: --lm-text wave21/q64/data/oracle_lm.txt (copy of data/eval_truth.txt)
# R4: oracle + 8/12
# R5: --merges 600

======================================================
FILE: wave21/q69/REPORT.md
# REPORT - Q69 decisive progress
## Results

## Next test

None on the text for Q69. The three missing pieces are external: (1) run q65's
blind 100-locus palaeographic pilot on the Yale images; (2) annotate ring
boundaries of the circular pages blindly; (3) continue the documentary search for a
second copy or a dated gloss. If a candidate reading ever appears, the gate of this
report is the checklist to evaluate it - held-out pages first, then variants, then
passages, then external confirmation.


======================================================
FILE: wave2/b6-line-grammar/REPORT.md
# B6 line grammar: position classes in the Voynich text and three generator controls
## Results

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

## Next test

1. Char-level order-3 Markov with explicit line-boundary tokens, to see whether
   a stronger morphological generator can close part of the gap.
2. Is line-final `-am` a line-end marker or a paragraph-end marker? Cross
   last-word endings with paragraph-final lines (`=Pt`).
3. Calibrate V on natural-language reference texts (Latin, Italian) and on known
   cipher outputs, to know whether V = 0.11 is large or small for real language.
4. Section-wise grammar (herbal, balneological, zodiac) and a GC2a replication
   after alphabet mapping.


======================================================
FILE: wave2/c2-solver/REPORT.md
# C2 solver - calibration on Naibbe
## Results

Held-out eval split (194 lines), identical configuration:

| run | char accuracy | token accuracy | LM score |
|---|---|---|---|
| **solver (3 restarts)** | **0.228** | **0.035** | -30,580 |
| control: random mapping | 0.123 | 0.014 | - |
| control: marginal-frequency mapping (no LM) | 0.126 | 0.021 | - |

Dev split, for reference: char accuracy 0.245, token accuracy 0.063.

**Verdict against the pre-registered criteria: NOT VALIDATED.**
Token accuracy 0.035 < 0.60 and character accuracy 0.228 < 0.80. The
descriptive "partial signal" flag (char accuracy >= 0.33) is not met either.
Per the pre-registration, the solver is **not** applied to ZL3b-n.txt; a
negative calibration is reported instead.

## Next test

Before any Voynich application: a mapping attack that uses the plaintext
bigram structure jointly over the prefix/suffix atom matrices (a latent-class
factorisation of the token bigram counts, mapped onto Latin bigram
statistics), plus simulated annealing over the atom-to-letter key instead of
hard EM. Re-run this same calibration (new pre-registration, same held-out
split) and only proceed to ZL3b-n.txt if the criteria are met.


======================================================
FILE: wave2/e1-bounds/REPORT.md
# E1 bounds - REPORT
## Results

## Next test

1. Replace the summary-statistic comparison with a **positional model**: fit `P(glyph | position class, previous word edge)` per line and test whether the end-to-start dependency survives conditioning on line position (first/middle/last word). This separates verse grammar from genuine word-to-word linkage.
2. Build an **explicit same-line-copy generator** (word i+1 derived from word i with a fixed edit rate) and calibrate the edit rate needed to reach ZL's 0.18 bits; compare its other statistics (hapax rate, vocabulary growth) with ZL.
3. Repeat the dep test on **Currier A and B separately** and on paragraphs vs labels, to see whether the dependency is uniform or carried by a subset.
4. Run the same statistics on a **sentence-unit Latin control** (not typographic lines) and on a **verse corpus** (e.g. Latin hexameter) - if verse structure alone reaches 0.18 bits, the anomaly dissolves.


======================================================
FILE: wave2/e3-replication/REPORT.md
# E3 replication: three findings attributed to alxbouchard/voynich-research
## Results

## Next test

1. Add known-answer corpora (Timm-Schinner generator and Latin prose) and calibrate the MI drop ratio and the A/B discriminant thresholds on them.
2. Test the Currier-A-specific line-final `-dy` excess on the GC transcription and on paragraph-final vs mid-paragraph lines to see whether it is a section/layout effect.
3. Re-run Suf2 with the original loader and pair construction exactly, to close the remaining 0.03-0.04 gap on the published ratios.


======================================================
FILE: wave3/a2-kircher/REPORT.md
# REPORT.md - A2 kircher: Voynich-related correspondence in Kircher's archives
## Results (numbers)

1. **Microfilm, verified.** Both orderings of the VFL inventory list `APUG 557 - roll 3550 - position 07` (fondo-order PDF p. 42 of 43; author A-Z PDF p. 29 of 43) and `APUG 562 - 3550 - 08`. The extent field is empty and both rows share MANUS no. 223571. **Control:** the same roll 3550 lists six unrelated FC manuscripts at positions 01-06, so position 07 is a specific slot and not a search artefact.
2. **Call numbers, verified.** EMLO records Baresch's letter as **557, fols 353r-354v** (27 Apr 1639, Archivio della Pontificia Università Gregoriana). voynich.nu gives **557 f. 353** (letters; Fletcher 1972 n.51: "PUG 557 f. 353. Prague, 27 April, 1639"). A third source, Neal's edition, ends "Pragae Anno Domini 1639. 27 die Aprilis".
3. **Folio 354r, unresolved.** Of **6** digitisation targets tested through the Wayback availability API, **5** exist (353r, 353v, 354v, 127r, 562/138r) and **1** does not: **354r returns an empty snapshot object**. Rechecked later with the same result. A further **5** targets (92r, 71r, 128r, 126r, 151r) all exist, and 568/288r exists. This is evidence of "no archived capture", **not** that the leaf is blank. The direct IMSS server now times out.
4. **Date conflict.** **27 April 1639** is supported by EMLO, Fletcher's note and Neal's edition (3 sources); **21 April 1639** by the voynich.nu chronology (1). Same document, two dates - keep 27 April as the primary reading, note 21 April.
5. **Other APUG letters.** EMLO independently confirms 557 f. 127r-v (Marci, 12 Sep 1640), 557 f. 64r-v (Marci, 12 Jan 1641), 562 f. 138r-v (Kinner, 4 Jan 1666); voynich.nu adds 562 f. 151 (5 Jan 1667); archived images exist for 92r, 71r, 128r, 126r. In total the Voynich-related chain has **11 documented surviving pieces**: **9 in APUG** (1 Baresch, 6 Marci, 2 Kinner), **1 at Yale** (MS 408A folder A), **1 at Prague** (VI B 12b f. 73). A **12th** APUG item, 568 f. 288r (`Literae incognitae`), is a possible but unattributed lead.
6. **Cover letter year.** Yale's EAD allows 1665 or 1666; EMLO and the 2024 edition give 19 Aug 1666; voynich.nu argues 19 Aug 1665. The edition also prints a 10 Sep 1665 Marci letter. **0 of these sources reconcile the two years**; both must be kept.
7. **Collection state.** The APUG project page states that the rebindings/restorations up to 1954-57 disordered the documents and lost the correspondence with the old index; 557's index also covers 568. **ICCU records 557A-B (458 leaves, two volumes, 1955 restoration) could not be rendered**: Manus Online is a JavaScript-only Liferay portal with no archived snapshot, so these figures remain A-grade, not independently verified here.

## Next test

Order **Priority 1** from `FINDING_AID.md`: a colour scan of **APUG, ms. 557, f. 353r-354v** plus a written description of **f. 354r**, the physical relation of 353/354, and the current A/B sub-cote.

Pre-registered decision rule:
- If Rome describes f. 354r as blank and no enclosure is recorded, close this face and stop the neighbourhood search (no new reference).
- If f. 354r is written, separate letter text, address, archive marks and any possible sample before any comparison.
- If any candidate sample is reported, it must first survive a method that identifies known copies and rejects comparable decoys, with one source passage and a precise prediction on the hidden part; without proven provenance, length or control, abstain.

Secondary test: compare any reported sample with the Voynich corpus using an independent method after the archive answers - not before.

======================================================
FILE: wave3/a3-marginalia/REPORT.md
# REPORT - A3 Marginalia philology
## Results

## Verdicts summary

| String | Language verdict | Origin implication |
|---|---|---|
| (a) f66r note | German SUPPORTED on 'der'; meaning UNDETERMINED | none determinable |
| (b) zodiac months | Northern French POSSIBLE (best of 5 candidates) | northern France / Belgium border zone, later annotator |
| (c) f116v | German SUPPORTED; Latin pseudo-Latin; dialect UNDETERMINED | German-speaking scribe, region unknown |

**Overall.** The marginalia do not come from one vernacular hand. Two strings
(f66r, f116v) are German; the zodiac month labels are best explained as
northern French and are a later hand. So "the writer's vernacular" is only
answerable per string: German for the two notes, northern French for the month
annotator. Any single-origin story for all marginalia is contradicted by the
language split (though a bilingual owner remains possible).

## Next test
1. Re-read the three strings from high-resolution Beinecke images with a
   vision-capable model, letter by letter, and record inter-annotator
   disagreement rates.
2. Check 'Musdel/Musmel', 'aberil', 'jong', 'iollet', 'augst', 'poxleber' in
   Lexer, Grimm (DWB), FWB, DOM and DCVB.
3. Compare ink and hand of the month labels with the f66r and f116v notes to
   decide whether they are one annotator or several.
4. Test the northern-French hypothesis against the astrolabe month list cited
   by Zandbergen (King 2001) with a formal variant list.

======================================================
FILE: wave3/b3-labels/REPORT.md
# B3 - Label catalog and repetition test
## Results

## Next test

B4 (label-image predictive test): test whether labels next to
depicted objects of the same kind agree more than labels within the
same page generally do. Given this negative result, B4 should
pre-register a within-page null (labels on one page share context) and
use an E-style degree statistic rather than R, on both ZL and IT,
with the same twin-diagram and zodiac-series comparisons.


======================================================
FILE: wave3/b5-sections/REPORT.md
# B5 - Section vocabulary profiles
## Results

## Next test

1. Within-language control: repeat the profile comparison between sections that
   share a Currier language (biological vs recipes, both B; pharmaceutical vs
   herbal-A pages) to see whether section adds anything beyond language.
2. Add GC (v101) and a glyph-equivalence table, then rerun with mapped alphabets to
   separate transcription convention from manuscript signal.
3. Fit a page-level model with section, language and hand as joint covariates and
   compare their contributions.


======================================================
FILE: wave3/c4-battery/REPORT.md
# C4 Discriminative Feature Battery
## Results

### 2. Nearest-profile verdicts (pre-registered rule, margin 1.0)

| matrix | SHUFFLE | CIPHER | LANGUAGE | GENERATOR | verdict | margin |
|---|---|---|---|---|---|---|
| equal-size sample (primary) | **3.44** | 3.91 | 4.83 | 6.85 | undecided | 0.47 |
| full size | **3.38** | 3.60 | 5.00 | 6.61 | undecided | 0.22 |
| size-matched 11,554 tokens (post-hoc) | **3.49** | 4.09 | 4.56 | 6.85 | undecided | 0.60 |
| ZL-length rewrap (F4, F5, F7 only) | 3.20 | 3.01 | **2.13** | 3.06 | undecided | 0.88 |

Every verdict is **undecided**: no class is closer by the pre-registered margin. In
the full 10-feature space the nearest individual corpus to the Voynich profile is
SHUFF_V (3.44), then NAIBBE (3.91), ITALIAN (4.77), LATIN (5.74), TIMM (6.85).
SHUF_V is nearest largely by construction: it shares F1, F2, F3, F8, F9 and F10
exactly with ZL, so it is a trivial neighbour and not independent evidence. Among
the independent corpora the nearest is NAIBBE, but only 0.9 z-units ahead of Italian
and well inside the undecided margin. When only line-dependent features are compared
on ZL-length-rewrapped text, LANGUAGE becomes nearest (2.13) - again without reaching
the margin.

Per-feature nearest corpus (primary matrix): F1 SHUF_V, F2 SHUF_V, F3 SHUF_V,
F4 ITALIAN, F5 LATIN, F6 SHUF_V, F7 NAIBBE, F8 SHUF_V, F9 SHUF_V, F10 SHUF_V.
Leave-one-feature-out reruns keep the verdict undecided in 9 of 10 cases (dropping F7
gives SHUFFLE); no feature is decisive.

## Next tests

1. Add independent cipher controls: Vigenere, homophonic substitution, transposition,
   and a cardan-grille generator; add the authors' actual Timm/Schinner code if it is
   obtainable.
2. Use language-appropriate suffix classes (or a script-neutral position statistic
   based on first/last glyph classes) so F7 is comparable across scripts.
3. Extend the Naibbe run to >= 20,000 tokens and add a second homophonic cipher so
   the CIPHER class is not a single corpus.
4. Run the battery on GC (v101) after normalising its glyph inventory, and on
   Voynich sections separately (herbal vs balneological) to see whether the profile
   is stable across sections.
5. Replace the ad-hoc z-distance with a proper generative classifier once more
   corpora exist (leave-one-corpus-out with a covariance-aware metric).


======================================================
FILE: wave3/c5-schwartz/REPORT.md
# C5 Schwartz - REPORT
## Results

### Outcome statistics (999 permutations; Delta in bits)

| corpus | words | types | S_edge | S_dep | hapax rate |
|---|---|---|---|---|---|
| **ZL** | 38,718 | 8,089 | **0.2400** | **0.1800** | **0.6927** |
| IT (replication) | 37,759 | 8,026 | 0.2347 | 0.1657 | 0.6886 |
| LATIN (control) | 20,547 | 5,687 | 0.5802 | 0.0318 | 0.6075 |
| TIMM (control) | 38,000 | 13,128 | 0.2040 | 0.0055 | 0.5846 |
| SHUF (control) | 38,718 | 7,891 | 0.2480 | -0.0036 | 0.5404 |
| **GEN mean (5 seeds)** | 38,718 | 7,925 | **0.2452** | **-0.0030** | **0.5319** |
| GEN SD | - | - | 0.0118 | 0.0008 | 0.0075 |
| GEN range | - | - | 0.2243-0.2534 | -0.0034 to -0.0015 | 0.5224-0.5404 |

All permutation p-values are 0.001, except S_dep for GEN and SHUF where the observed MI is at or below the permutation
mean (p = 0.96-1.0). Magnitudes carry the information (as in E1).

## Next test

1. Add a third calibration target (the frequency spectrum, e.g. the share of types at count 1-3) and refit; if the
   hapax gap cannot be closed while keeping TTR, the vocabulary tail is a genuine failure of the procedure.
2. Parameterise the copy source explicitly (window W, recency weight) and solve for the adjacent-copy share needed to
   reach ZL's 0.18 bits of S_dep; compare with the TTR cost. Prediction: reaching 0.18 requires most adjacent pairs to
   be near-exact copies, which would collapse the type count.
3. Add the E1 positional model (line-position classes) to see whether any line-grammar component can raise S_dep
   without a copying channel.
4. Compare the frequency spectrum and vocabulary growth curve of GEN vs ZL vs Timm to locate where the tails differ.


======================================================
FILE: wave4/a4-people/REPORT.md
# REPORT.md - A4 people and libraries
## Results (numbers)

1. **Four dossiers** delivered (Baresch, Horčický de Tepenec, Marci, Kircher),
   with **25 archive pointers** in `data/archive-pointers.csv`: 10 Tepenec, 6 Marci,
   5 Kircher, 4 Baresch. Grades: **5 D, 16 A, 3 A/S, 1 S**. Four pointers (Baresch
   APUG letter, Marci NKP printed works, Kircher APUG letters, Kircher scattered
   letters) were checked online in this run; the rest are marked as documented in
   scholarly sources or unverified.
2. **Baresch (1580/85-1650/55).** Profession: jurist, relator at the Highest Prague
   Burgrave court 1630-1646 (**A**), and alchemist; the Wikipedia label "antique
   collector" is unsupported (**S**). Exactly **1** extant letter (APUG 557 f.
   353r-354v, dated 27 April or 21 April 1639 depending on the source). **0**
   library catalogues: the only statement about his library is Marci's of 1662; its
   fate is Marci's library -> Sagan -> disappeared.
3. **Horčický de Tepenec (1575-25 Sep 1622).** **8** books with his numbered ex
   libris are known, incl. the Voynich MS (no. 19), preserved in **6** institutions
   (Strahov 2, NK ČR 3, Olomouc 1, Charles University 1, Beinecke 1). His autograph
   testament is **Národní archiv, Jesuitica XLVI 4** (**D/A**), with **no book list**;
   **0** estate inventories survive (probably destroyed in the 19th c.). **4**
   relevant pages were located in the Viennese Hoffinanz index books (Bücher 687,
   689, 699) plus the nobilitation request (NA, Stará manipulace S 209 h 187). The
   "botanical garden" is the Jesuit garden at Smíchov, which he managed.
4. **Marci (13 Jun 1595-10 Apr 1667).** **Rector in 1662** of the Charles-Ferdinand
   University (**A**, two Wikipedia source families), protector of the secular
   faculties 1654. His papers: the library went to his son Johannes Ludwig, then to
   the Augustinian house at **Sagan (Żagań)**, and **disappeared without trace**
   (**A** - Smolka 2016 via Zandbergen); the original will is in the **Strahov
   diplomatary** (**A** - Ryba 1969); his letters to Kircher are in **APUG**. The
   2024 edition prints **61 letters (1640-1666)**: **38 Marci -> Kircher**, **1
   Kircher -> Marci**, **16 Caramuel-related**, 2 Kinner, 1 Schönborn, 1 Friesen,
   2 other. The claim that Kircher's letters to Marci "never survived" needs
   qualifying: one Kircher->Marci letter (9 Dec 1656) is printed, so only the
   letters received by Marci are lost.
5. **Kircher (2 May 1602-27 Nov 1680).** His correspondence catalogue contains
   **2,686 records**, of which **2,259 letters** are at **APUG** (Carteggio
   Kircheriano 555-568) and most of the remaining **422** in other European
   archives; **55** further Kircher-related letters. His museum, founded 1651 from
   the Donnini donation, was catalogued by De Sepi (1678) and Bonanni (1709) and
   definitively dispersed by the 1913 decree (objects now in the Museo Nazionale
   Etrusco, Museo Nazionale Romano, Castel Sant'Angelo/Palazzo Venezia, and the
   Pigorini/ Museo delle Civiltà).
6. **Discrepancies recorded rather than resolved:** Baresch letter 27 vs 21 April
   1639; Marci cover letter 1665 vs 1666; Tepenec's birthplace Krumlov vs
   Bojanovice; Tepenec death September vs August 1622 (one source); Marci dean
   "eight times" vs "continuously"; Kircher born 1601 vs 1602; Marci "studied under
   Kircher" (impossible as stated - S).

## Next test

1. **Národní archiv, Prague:** order a scan of *Jesuitica XLVI 4* (Tepenec's
   testament) and the Mělník correspondence registered at FHKA Bücher 699 f. 552r.
2. **Strahov Library:** find and order the 1666 Marci will from the diplomatary
   (using Ryba 1969, pp. 95-108, for the shelf mark).
3. **Archiv hlavního města Prahy:** search the Old Town records for an estate
   inventory of Georg Baresch (died 1646-1662); it is the only possible source for
   his library list.
4. **APUG, Rome:** order APUG 557 f. 353r-354v with a written description of
   f. 354r (as A2 already requested).
5. Open the 2024 Marci edition at p. 35 ("Základní přehled souboru") to extract the
   repositories of the Caramuel and other non-Kircher letters, then query those
   archives.

Pre-registered decision rule: if steps 1-3 find no book list or inventory, the
Baresch/Tepenec library question is closed as a documented negative and the
dossier becomes the final deliverable for that thread.

======================================================
FILE: wave4/b4-label-registers/REPORT.md
# B4 - Label registers: token overlap and label repetition
## Results

## Next test

Given the negative picture for real illustration labels, the next test
should be the label-image predictive test (B4 sibling in PLAN): using
the extended catalog, ask whether labels next to depicted objects of
the same kind (twin stars, repeated nymph poses, same jar shapes)
agree more than labels within the same page generally do - a
within-page paired design, on both ZL and IT, with the same
permutation machinery and a null that keeps page and locus structure.
A second useful step: extend the catalog to the `&Lz` zodiac series
and test label repetition across the 12 zodiac diagrams against the
star-chart labels.


======================================================
FILE: wave4/b7-paragraphs/REPORT.md
# B7 paragraph structure: initial and final word slots in the Voynich text
## Results

### 4. Confirmatory summary

| test | ZL observed | ZL null (mean [95%]) | p | Holm | IT observed | IT null | replicated |
|---|---|---|---|---|---|---|---|
| S1 initial TVD | 0.903 | 0.654 [0.671] | 0.001 | 0.004 | 0.900 | 0.656 | yes |
| S2 gallows OR | 48.5 | 3.03 [3.32] | 0.001 | 0.004 | 45.9 | 3.11 | yes |
| S3 final TVD | 0.704 | 0.615 [0.631] | 0.001 | 0.004 | 0.697 | 0.608 | yes |
| S4 initial/final overlap | 0.000 | 0.114 [0.053-0.176] | 0.002 | 0.004 | 0.000 | 0.102 | yes |

All four thresholds, the Holm correction and the IT replication criterion are
met. The gallows test was pre-registered one-sided for enrichment; the depletion
side is not tested (p_less = 1).

## Next test

Whether the initial word depends on the preceding paragraph's final word
(paragraph chaining). A language-like text should show final-to-initial
dependence across paragraph boundaries; a generator without long-range structure
should not. The same test can be run on the Timm/Schinner self-citation
generator, whose controls already produce no position structure in B6.


======================================================
FILE: wave4/c6-robustness/REPORT.md
# C6 - Transcription robustness of the three strongest text findings
## Results

## Next test

1. Recover the published v101 tables from the GIF images (OCR or manual entry)
   and replace the learned table with a documented one; the two can be compared
   entry by entry.
2. Adjudicate the ambiguous entries (`9`, `8`, `A`, `C`) against the Yale scans.
3. Repeat F1-F3 on STA or any further independent transcription.
4. Within-language section control (B5 next test 1) to see whether section adds
   anything beyond Currier A/B.


======================================================
FILE: wave4/d3-page-order/REPORT.md
# D3 page order - REPORT
## Next test

- Fetch the earlier Layfield & Davis 2026 paper (Digital Humanities Quarterly 20(1)) and repeat
  the TF-IDF check with LSA exactly as they define it (their stop-word heuristic, 40-word
  documents, k = 75), with a Latin nested-quire control (Aberdeen Bestiary structure is in
  their Table 3) to see whether the conjoint/facing difference survives Currier stratification
  in their own estimator.
- If a singulion reading is adopted, rerun the section-vocabulary (B5) and label (B3) analyses
  on paragraph text joined in singulion order to test whether paragraph continuation across
  pages improves the language-model fit - a sharper order-dependent test than boundary MI.


======================================================
FILE: wave4/d4-scribes/REPORT.md
# D4 - Scribe attribution from text features
## Method (summary; full detail in PRE-REGISTRATION.md)

Per page: 40 suffix-class frequencies (top 20 two-character and top 20
three-character word endings), h2 (conditional character entropy), TTR,
Herdan C, mean and sd word length, short (<=3) and long (>=8) token fractions
= **47 features**, z-scored. (The pre-registration text says 46 dimensions;
that was an arithmetic slip - the listed feature set is 40 + 7 = 47. The
feature list, not the count, governed the analysis.)

- k-means, k = 2..10, 200 restarts, seed 0; k chosen by silhouette.
- Diagonal-covariance GMM, k = 1..10, 20 restarts, seed 0; k chosen by BIC.
- Agreement with Currier A/B: adjusted Rand index (ARI), normalised mutual
  information (NMI), Hungarian best-match accuracy.
- Controls: permutation null (1000 shuffles), token-resampling null (100
  structureless corpora with the same page sizes and unigram pool, whole
  pipeline rerun), split-half reliability (odd/even lines), and
  cross-transcription replication.

## Results

## Verdict against the pre-registered decision rules

- **2-structure supported** required BIC-best k in {2, 3} AND ARI(k = 2) >=
  0.30 with p <= 0.01. The alignment clause passes (0.857, p = 0.001); the
  BIC-k clause fails (k* = 6). **Not literally supported.**
- **5-structure supported** required BIC-best k in {4, 5, 6} AND split-half
  ARI >= 0.50 AND ARI(k = 5) < 0.30. The first passes, the second fails
  (0.441) and the third fails (0.343). **Not supported.**
- Literal outcome: **other structure (BIC k = 6) with no reliable structure
  beyond k = 2**.

Substantively, the evidence is consistent and one-sided: text features
robustly recover **2 groups that are Currier A/B** (ARI 0.86, split-half
0.90, cross-transcription 0.98, far outside every null). There is **no
reliable evidence for about 5 groups** at page level: the k = 5-7 solutions
are BIC-favoured but unstable across half-pages and transcriptions, and they
track manuscript sections rather than a stable 5-way partition. This does not
refute Davis's five hands; it says page-level text statistics do not
recover them.

## Next test

Line-level rather than page-level clustering **within Currier B**, where a
page may contain more than one hand: split pages into runs of lines and test
whether a 3-4 way hand structure appears once the A/B contrast is removed.
If Davis's published hand table is available, pre-register a direct
comparison on that subset.


======================================================
FILE: wave5/a5-archive-packets/REPORT.md
# REPORT - A5 archive packets
## Results

- **Packet A (APUG):** 1 letter; **7 core items - 1 Baresch + 6 Marci - totalling 12 faces** (Baresch bifolium: 4 faces, f. 354r included; Marci: 8 faces across 6 letters). Plus 4 optional context items (2 Kinner letters, index leaves, 568 f. 288r), an 8-point attachment checklist, and the physical-description questions for f. 353-354.
- **Packet B (Beinecke):** 1 letter; **6 request lines** (B1 Rosettes MSI, B2 other MSI inventory, B3 new-MSI proposal, B4 bulk full-resolution download, B5 seven missing TIFFs, B6 digital-library link), an 11-point checklist, and citations to the IIIF record 2002046 and the 2014 Lazarus release.
- **Why the requests are bounded this way:** public MSI covers only **10 pages of the 213 IIIF canvases (4.7%)**, i.e. **203 canvases (~95.3%) without MSI**; the public MSI release is **45.16 GB**, while the visible-light set is **2,507,397,713 px (~2.51 GP)**. The letters therefore ask for existing data first, and only conditionally for new capture.
- **Validation:** `src/check_register.py` ran **39 checks, 0 failures, PASS** (V1 11, V2 11, V3 5, V4 12).
- **Deliverables:** `PACKETS.md` (2 letters, 2 item tables, 2 citation blocks, 2 checklists), `REPORT.md`, `data/request_register.json` (11 APUG items), `src/check_register.py`.

## Next test

1. Fill the placeholders with Matt's details and send Packet A through the APUG contact form (outbound - requires Matt's decision).
2. On receipt of the *modulistica*, paste the A.3 item list into it, keep the register as the copy of record, and re-run `python3 src/check_register.py` after any edit.
3. Send Packet B to beinecke.library@yale.edu with the project description and publication plan attached; log any reply.
4. If APUG answers about f. 354r (content, blank, or archive mark), record the answer as a new finding - it is the one face never seen.

======================================================
FILE: wave5/b8-neighbors/REPORT.md
# B8 neighbor structure - REPORT
## Results

## Next test

1. Repeat Experiment 1 with size-matched prose in several languages (English, Italian, German) and with the Naibbe cipher applied to each, to turn the single Latin point into a language/cipher band.
2. Decompose the suffix-class dominance: vary the class definition (1 glyph, 3 glyphs, stems, Brown clustering) and test whether the class model's advantage comes from morphological classes or from mere frequency pooling.
3. Test section-wise neighbor structure (Currier A/B, herbal vs astronomical) - the aggregate may hide a locally stronger grammar.
4. If GC can be normalized at the word level, replicate the lag-2 null there; otherwise use the Yale IIIF scans only for the section split.

======================================================
FILE: wave5/b9-paragraph-chain/REPORT.md
# B9 paragraph chaining: does a paragraph's initial word depend on the previous paragraph's final word?
## Results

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


======================================================
FILE: wave5/c7-ciphers/REPORT.md
# C7 cipher families: which cipher or generator family reproduces the Voynich anomaly profile?
## Results

### Verdict

**No family reproduces the anomaly profile.** None reaches even a partial
match (three of four criteria). The decisive failures:

- **Position effects (M2) fail for every family.** The best family value is
  NAIBBE F7b = 0.0019, 12x below ZL (0.0226) and 13x below IT (0.0243); the
  Latin control itself is 0.0012. No cipher or generator tested creates
  position structure anywhere near the Voynich's.
- **Within-line dependency (M1) is reached only by VIG (0.1488)**, and that is
  a key-periodicity artefact, not preserved plaintext structure: the repeating
  key makes the shift difference between adjacent words a function of word
  length, and F4 falls monotonically with key length - 0.1964 (key of 3),
  0.1488 (7), 0.1119 (12), 0.0069 (random 200-letter key) - while h2 rises to
  4.27 and F5 to 0.125 (exploratory, post hoc; see below).
- **The entropy signature (M3) is reached only by NAIBBE (h2 2.105)**, which
  nonetheless has essentially no within-line dependency (0.0040), no position
  effects (F7b 0.0019) and no across-break dependency (0.0025).

Descriptive profile distance to ZL (pre-registered formula, ranking only):
NAIBBE 1.36, RUGG 1.49, TIMM 1.75, HOM 1.92, NOM 2.00, TRANS 2.23, VIG 3.18.
The ranking is dominated by the h2 term for NAIBBE/RUGG and is not evidence of
a match - every family is far from the target on F4 and F7b. The Latin control
(d = 1.60) would rank between TIMM and HOM, which shows the ranking is not
discriminative.

### Exploratory (post hoc, not part of the verdict)

1. **Vigenere key length** (data/exploratory.json): F4 0.1964 / 0.1488 / 0.1119
   / 0.0069 for keys of length 3 / 7 / 12 / 200 random letters; F5 follows the
   same pattern (0.1763 / 0.1252 / 0.1014 / -0.0196). The M1 pass is an artefact
   of short-key periodicity interacting with word lengths, and it vanishes
   with a long key.
2. **Self-citation copy strength** (same file): raising the Timm copy
   probability from 0.55 to 0.80 to 0.95 does not raise F4 (0.0033, -0.0041,
   -0.0064). Stronger copying of whole words does not approach the Voynich
   dependency either.

## Next test

1. **Chaining generators**: build a family whose next word is derived from the
   previous word's final syllable (last syllable -> next onset), sweep the
   chain strength, and find the strength needed for F4 = 0.18. This tests
   whether the anomaly is reachable by any simple local mechanism at all.
2. **Resegmentation**: take a continuous glyph stream from a Voynich-like
   generator and cut it into words with a Voynich-like length process; measure
   F4. If arbitrary resegmentation alone produces ~0.18, the anomaly is about
   segmentation, not about the writing system.
3. **Verse Latin** as plaintext for the same family set (E1's open question).
4. Replicate F7b with a richer position model (first/last two glyphs, word
   length) to see which part of the word carries the Voynich position effect.


======================================================
FILE: wave5/d2-ink/REPORT.md
# D2 - Ink, pigment and page anomalies in the Yale scans of MS 408
## Results

### 4. Retouching, pigment by section, two ink layers - summary

- **Retouching**: no page shows a signature that survives its control. The two candidate pages (40v, 95v) are explained by dense illustrations, and every pre-registered retouch test failed its positive control, so the honest statement is *no evidence, with low sensitivity*, not *no retouching*.
- **Pigment by section**: no significant difference (stage 2); descriptive wash hue differences are within the repeatability noise.
- **Two ink layers**: no evidence, and the only pre-registered detector (BIC) is invalidated by its paper negative control.

## Next test

1. Fetch full-resolution derivatives for a subsample (e.g. 10 pages) and repeat the stroke-radius and per-stroke metrics there, where strokes are 4-8 px wide.
2. Use the 2014 Lazarus multispectral set for the 10 pages that have it (1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v): PCA/MNF band selection and ink-spectra unmixing are the only way to test two ink layers properly.
3. Request multispectral imaging of the sampled pages from the Beinecke (see D1 report for the contact path), or at least flat-field calibration targets with any future capture.
4. Per-stroke segmentation (connected components of the deep-ink mask) to test whether stroke darkness is spatially clustered along text lines - the retouch signature - instead of whole-page histograms.


======================================================
FILE: wave5/d5-pen-pilot/REPORT.md
# D5 Pen Pilot - Report
## 4. Results

## 7. Next test

1. Recruit the 2 development writers and run the pre-controls C0-C3 (about 2 weeks). C3 is the real-data analogue of 161's failed injection check; if it fails, the validation key stays sealed.
2. If C3 passes, run the 6 validation writers and open the decision classes.
3. Cheaper desk alternative if no calligraphers are available: apply R1 to the public quill photographs used by study 161 (Kakimori, Mori no Teroru's two pen states) with their documented dip marks, to compare R1 and R2 and estimate J from real ink. This does not replace the blind pilot but would already test whether the fade penalty is the failing part.

======================================================
FILE: wave6/b10-meter/REPORT.md
# B10 meter: line lengths, syllable proxy and line-final constraints in the Voynich text
## Results

### 5. Pre-registered verdicts

| corpus | S1 regularity | S2 preferred lengths | S3 final constraint | composite |
|---|---|---|---|---|
| ZL | inconclusive | prose-like | prose-like | **prose-like** |
| IT | inconclusive | prose-like | prose-like | **prose-like** |

## Verdict

**Not metrical.** The Voynich line behaves like ragged-right prose in every
length statistic: CV of syllables per line around 0.41 (prose 0.09-0.38
depending on layout model, hexameter 0.08), no preferred lengths (N_eff 17.6
vs 4.7 in hexameter), and no metrical specialization of the final word
(V = 0.08 by syllables, flat position profile, zero compensation). The one
strong line-position effect is morphological: line-final words have distinctive
endings (V = 0.34 on the last two characters), stronger than in hexameter, but
without the fixed metrical slot that defines verse finals. The honest summary
is: a decorated line end, not a measured line.

## Next test

Pre-register a line-final *ending class* test with a matched category budget:
compare the Voynich final-word ending distribution to (a) its own middle words,
(b) Latin prose and hexameter finals, using the same number of pooled
categories and a permutation null that preserves each language's ending
inventory. Also test whether the final word is predictable from the penultimate
word (cadence) and split by Currier A/B. If line-final morphology is a scribal
line-completion habit, it should be independent of line length; if it is a
cadence, it should interact with the syllables of the rest of the line.


======================================================
FILE: wave6/d6-fullres/REPORT.md
# D6 - Full-resolution audit of the D2 ink anomaly analysis
## Results

### 5. Does resolution change any verdict? (R1, R2)

**R1 metric drift** (full-res minus 1600, in D2 40-page MAD units):

| stage | metric | max abs(z_delta) | median abs(z_delta) | resolution-sensitive? |
|---|---|---|---|---|
| 1 | ink_L5 | 0.61 | 0.09 | no |
| 1 | contrast | 0.29 | 0.06 | no |
| 1 | coverage | 0.14 | 0.03 | no |
| 1 | ink_b | 3.6e6 | 1.1e3 | flagged, but values are unchanged (<= 0.18); the 1600 MAD is 4.7e-8 |
| 1 | stroke_radius | - | - | ratio 1.0 on 11/12 pages; 68r 16.0 -> 1.0 |
| 2 | wash_b | 0.82 | 0.14 | no |
| 2 | deep_frac | 0.53 | 0.03 | no |
| 2 | cov25 | 0.37 | 0.03 | no |
| 2 | bg_tile_sd | 1.43 | 0.14 | no |
| 2 | stroke_radius25 | - | - | ratio 1.0 on 12/12 pages |

**R2 call sets** (D2 at 1600 restricted to the same 12 pages vs D6 at full res): every family whose raw set differs is explained by a known non-diagnostic metric or by the reference population:

- A1 differs: D2 called ink_b on 7 pages plus coverage on 40v and 95v; D6 calls ink_b on 3 pages plus coverage on 40v and 95v plus 68r ink_L5. The ink_b sets are uninterpretable at both scales; 68r ink_L5 is z=-2.68 against the 40-page reference. The two coverage calls are identical.
- A3 identical (40v only, untrusted at both scales).
- A4 differs in membership (3r and 82v drop, 67r and 93v appear) but is non-specific at both scales (half control 6/24 at full res, 13/80 at 1600).
- S2-A1 differs (2 new calls), both z < 3 against the D2 reference. S2-A4 differs by the same 68r call. S2-A3 identical (empty).

**Verdict: resolution changes no D2 verdict that rests on an interpretable metric.** The only R1-flagged metric (ink_b) is numerically unchanged and was already declared non-diagnostic; stroke radius remains degenerate at full resolution (median 1.0 px on 12/12 pages; on 3r the ridge distance distribution is p50 1, p90 2, p95 5.4, p99 101, max 215 - the 'ridge' set mixes 1-px antialiasing with the interiors of large filled illustration areas, so it is not a stroke-width measure at any scale).

## Summary - status of each D2 verdict

| D2 family | D2 (1600) | D6 (full res) | Verdict changed? |
|---|---|---|---|
| A1 page outlier | no trusted call | no trusted call (same coverage pages; ink_b non-diagnostic; extra call reference-driven) | no |
| A2 section pigment | calls retracted | not testable (n=2/section), descriptive only | no |
| A3 retouching | hit untrusted, control insensitive | hit untrusted, control insensitive | no |
| A4 tile anomaly | non-specific | non-specific | no |
| S2-A1 | none | 2 calls, reference-driven (z 2.2-2.9 vs D2 ref) | no |
| S2-A2 | none | not testable, descriptive only | no |
| S2-A3 two layers | none, BIC invalidated | none, BIC invalidated again | no |
| S2-A4 | none | 68r, reference-driven | no |

## Next test

1. Per-stroke segmentation at full resolution (connected components of the deep-ink mask) with stroke darkness tracked along text lines - the retouch signature - instead of whole-page percentiles.
2. A retouch control that injects a faint layer (mid-tone wash over paper) rather than darkening saturated ink, so the detector's sensitivity can actually be established.
3. Multispectral data (the 10 Lazarus pages: 1r, 8r, 17r, 26r, 47r, 70v1, 71r, 93r, 102v1, 116v) for a real two-ink test; 71r, 93v and 116r of this sample touch that set.
4. Flat-field calibration targets with any future capture, to make page-level ink metrics comparable across pages.


======================================================
FILE: wave6/f0-matrix/REPORT.md
# REPORT.md - F0 decision matrix
## Results (numbers)

The full matrix is in DECISION_MATRIX.md. Summary:

- **Six families, six statuses.** Natural language: strained. Verbose cipher: strained. Hoax/meaningless: strained. Constructed language, shorthand, glossolalia: plausible but untested, with no control corpus ever run for any of them.
- **No family is established or refuted.** The one hard constraint that survived every wave: no tested cipher or generator family reproduces the anomaly profile (wave5/c7-ciphers: seven families, none reaching even three of four criteria; position NMI fails for all, best 0.0019 vs 0.0226).
- **The strongest single fact for the "language" side** is the replicated position grammar: line V = 0.1127/0.1214 (ZL/IT), paragraph-initial gallows OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
- **The strongest single fact against simple language** is the word-level profile: G = 0.046 bits (Latin 0.443), no lag-2, no paragraph chain, no formulaic pairs (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- **The strongest single fact against a pure cipher** is within-line dependency 0.180 vs Naibbe 0.004 (42x), and the information bound: a substitution layer cannot create more dependency than its plaintext has (wave2/e1-bounds; wave5/c7-ciphers).
- **Five most surprising facts with effect sizes** (DECISION_MATRIX.md section 4): (1) S_dep 0.1800 bits, 5.7x Latin, 42x Naibbe, no family within 12x on position NMI; (2) paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); (3) word-level Markov gain 0.046 = Naibbe exactly, suffix-class capture 2.66-3.25, no lag-2; (4) line-final -dy: pooled OR 0.838 but 2.186 on Currier A vs 0.695 on B; (5) text features recover Currier A/B (ARI 0.857) but the BIC-best k=6 solution is unstable (ARI 0.294, 47th percentile of a structureless null) and tracks sections, not the five hands.

## Next test

Per family, the decisive test is stated in DECISION_MATRIX.md; the project-level priority is the positive-control problem: find any explicit mechanism (position-aware generator, reshuffled/segmented cipher stream, or verse Latin) that reproduces F4 ~ 0.17 and F7 ~ 0.022 simultaneously. Until one does, the anomaly list discriminates nothing between the remaining families, and the final report should say so.


======================================================
FILE: wave6/x1-refill-visibility/REPORT.md
# X1 - Is a refill always visible?
## 4. Results

All twelve pre-registered predictions pass (`src/check.js`, outputs `data/results.json`, `data/cases.csv`, `data/profiles.csv`).

| ID | What it tests | Outcome | Numbers |
|---|---|---|---|
| P1 | identical histories (control) | pass | same-path diff 0; analytic vs RK4 `1.03×10^-13 q0` |
| P2 | volume conservation, 18 runs | pass | worst residual `1.86×10^-15 C` |
| P3 | L0, refill mid-stroke, V > 0 | **not identifiable** | max diff 0; `V_end = 0.4667C` in both |
| P4 | L0, exhaustion, 1 refill vs 2 | **event yes, split no** | restart at 8 mm both; 66 mm inked both; refill counts 1 vs 2; diff 0 |
| P5 | L0, recovery vs refill | **not identifiable** | diff 0; hidden `M_end` 0.400C vs 0.800C; `V_end` equal |
| P6 | L1, speed matching, 200 bins | **not identifiable** | max diff `2.06×10^-13 q0`; `v_B` 2.5055-3.1187 mm/s; deposit 0.137430 uL both |
| P7 | L1, speed known = 5 | **identifiable** | consistency residual exactly `0.2 q0` after the refill; control `2.5×10^-15 q0` |
| P8 | L1, upward jump ratio 3 | **ambiguous** | max diff `5.15×10^-14 q0`; `v_B` 1.0491-5.0 mm/s |
| P9 | L1, upward jump ratio 8 | **input proven** | `8 > q(1)/q(10) = 5.39855`; required `v = 0.653` mm/s < 1 |
| P10 | L1, recovery vs refill | **not identifiable** | diff 0; `M_end` 0.8199C vs 1.0699C; `V_end` equal |
| P11 | L15, refill while saturated | **not identifiable** | diff 0; `V_end = 0.3667C` both (>= knee 0.15C) |
| P12 | L1, third stroke, 30 mm | **distinguishable** | 0.136686 vs 0.082611 uL; ratio 0.604388 = `2 - e^{1/3}` |

Control required by the task: two identical reserves must give identical profiles. Explicit check C1: reserve 0.4C with hidden total ink 0.4C versus 0.9C gives max diff exactly 0. The same follows from P5, P10 and P11, where the two histories have equal `V_end` and equal profiles although `M` differs.

## 7. Next test

The only designed way to separate reserves that a deposit profile confuses is to append a controlled stroke (P12), which requires a physical experiment, not an old page. The minimal experiment: a real quill, an ink whose deposited volume is measured independently of darkness, fixed speed and contact, repeated identical loads, and a recovery pause of controlled duration. Its purpose would be to estimate `K` and `tau` and to test whether a refill and a pause recovery can be told apart in `V` at all. On the manuscript side, the useful next step is instead the BORNE.md bound: a *sufficient* condition on total deposited volume versus capacity, which does not depend on the speed history.


======================================================
FILE: wave6/x2-ink-bound/REPORT.md
# X2 - Independent replication and extension of the ink bound
## 4. Results

## 6. Next test

A bench test with a real nib on a microbalance: weigh the pen full, empty and after each dip to measure
`C_int` and `m` separately, deposit a known stroke on a weighed substrate to measure `M`, and repeat with an
evaporating ink to test whether `C_tot = C_int + m` and the pre-concentration caveat are realized. For the
manuscript itself, the missing input is an imaging method calibrated to ink mass, which does not exist yet.


======================================================
FILE: wave6/x3-pause/REPORT.md
# X3 - Pause without added ink: can the inversion be told from a real refill?
## 7. Results

## 8. Identifiability verdict

1. **The inversion is not identifiable.** It is shared by pauses and by small dips
   (section 4.2), and the late-window signal is below the noise (AUC <= 0.68). Nothing
   in this work supports reading "surplus then deficit" as evidence of a pause, or its
   absence as evidence of a refill.
2. **The two histories are separable only conditionally.** Under the pre-registered
   primary assumptions (equilibrated dip, iid additive noise, known pause duration) the
   pre-registered verdict is *identifiable* at D5 central noise (BER <= 0.2%) and
   *partially identifiable* at the pessimistic bound (BER 6% for the smallest dip).
3. The separation collapses (BER 0.27-0.50) if the dip fills only the tip, if pause
   duration is unknown and long at pessimistic noise (11% false refills), if noise is
   strongly multiplicative, or if there is no pre-event segment.

The honest one-line answer: **the deposit profile alone does not identify the
mechanism behind the inversion; it separates the two histories only when the dip
equilibrates the compartments, the pause is short or known, the noise is close to
independent, and a preceding segment is available.**

## 10. Next test

1. On a real pen bench (the other project's ESSAI.md), measure paired 5 s rests
   *without* ink contact against dips of controlled uptake on the same pen and paper,
   with a mass channel independent of grey level. That is the only way to fix the
   dip-loading model, which is what decides the verdict.
2. Film the pause: the tip state during the lift (its darkness before the stroke) is
   the physical quantity that distinguishes exchange from refill; a profile-only
   measurement throws it away.
3. If only scans are available: measure along lines with many bins and a long clean
   pre-event segment, and pre-register the free-gain model of section 5; do not
   attempt a refill call from a single inversion.


======================================================
FILE: wave7/e4-decisive/REPORT.md
# REPORT.md - E4 decisive tests: what would change our mind
## Results

### 2. Mind-changing observations (DECISIVE_TESTS.md, summary table)

| Family | To Leading | To Excluded |
|---|---|---|
| Natural language | a matched corpus or mechanism reproducing h2 <= 2.5, F4 >= 0.15, F7b >= 0.020 | 12+ natural corpora all at F4 <= 0.08, F7b <= 0.006 |
| Constructed language | conlang inside the band on the fingerprint and paradigm regularity | all conlangs >= 3 SE away on h2 or G while Voynich morphology looks natural |
| Verbose cipher | resegmentation or position-conditioned homophones reaching F4 >= 0.15 or F7b >= 0.020 | stream x segmentation grid all below F4 0.08, F7b 0.008 |
| Hoax | a <= 50-parameter generator reproducing the fingerprint | >= 200 parameters needed, or worst MDL |
| Shorthand | shorthand corpora in the band with language-like G | all shorthand at G >= 0.2 while Voynich is 0.046 |
| Glossolalia | transcripts matching the triple with context-explainable sections | far outside on vocabulary or section structure |

## Next test

Run the cheap audits first: T01 (S_dep under four glyph inventories), T02 (S_dep
after conditioning on line position), T15 (concentration on ZL/IT disagreement
lines) and T03 (A/B and section decomposition), about 3.5 days in total. They can
remove an anomaly from the constraint set, which changes every family ranking at
once. Then T05 (position-conditioned homophones) and T06 (chaining generator),
which are the first explicit attempts to reproduce the Voynich triple.


======================================================
FILE: wave7/g1-position-dependence/REPORT.md
# G1 position-mediated - REPORT
## Results

## Verdict

**Position in line does not explain the within-line dependence of the Voynich
text.** At the glyph-boundary level (E1's 0.18-bit anomaly) the bias-corrected
residual after conditioning on position-class pairs is 0.196 bits (share 1.05,
p = 0.005); at the word-identity level it is 0.110 bits (share 0.95). Both are
far above the pre-registered 0.02-bit / 0.20-share thresholds, and the IT
transcription replicates. The same holds for Latin at the glyph level, while
Latin at the word level loses about a third of its dependence - the expected
behaviour of prose. The Voynich text's strong position grammar (reverse MI
0.172 bits for word identity, 15x Latin) is real but is not the source of the
adjacent-pair dependence: the 0.18-bit anomaly is not line mechanics.

## Next test

1. Condition on exact position pair and word length jointly, with a
   size-matched Latin/Italian reference, to see whether any positional variable
   at all can absorb more of the residual.
2. Decompose the residual by mechanism: is it suffix-class chaining (B8's class
   model), repeated words at short range (copying), or something else? Fit
   `P(Y | X, C)` with X collapsed to stem/suffix and compare.
3. Run the same position-conditioned analysis on Currier A vs B and on
   paragraph-initial vs continuation lines, where B6 found different edge
   behaviour.
4. If a paragraph-structure effect is suspected, add a paragraph-level position
   variable (line index within paragraph, first/last line) - B7's territory.


======================================================
FILE: wave7/g2-suffix-grammar/REPORT.md
# G2 suffix-class transition grammar - REPORT
## Results

## Summary verdict

- **Constrained/generated?** Not like the TIMM generator: ZL/IT have far more
  directional structure (M3 excess ~0.024 vs -0.006), much lower sparsity, and a much
  less concentrated matrix. Not like NAIBBE either on M4 (ZL -0.014 vs NAIBBE -0.069).
- **Natural?** On all four measures ZL and IT are indistinguishable from Latin and
  Italian at matched size. M3 is the only measure that separates the natural texts
  from the generator control, and there the Voynich excess falls inside the
  natural-language band.
- **Honest bottom line:** the matrix tests do not distinguish the Voynich transition
  grammar from natural-language prose, and they do distinguish it from the tested
  constrained generator; but two of the four pre-registered measures are saturated and
  the fourth is overfitting-dominated, so this is weak evidence, not proof of
  "language". The matrix alone cannot settle cipher vs language vs meaningless text.

## Next test

Pre-register a power-based version of M4 before running it: simulate natural-language
class sequences with a known second-order component (e.g., 10-30% copy rate) at 10k,
20k and 40k pairs to find the sample size where G2_cv becomes positive for Latin-like
morphology. Then apply the same size to ZL/IT and to a deliberately constrained
template generator. In parallel, replace D_sym with a bias-corrected mutual
information I(C_i; C_{i+1}) estimated against the matched shuffle null, and repeat the
whole battery on the GC (v101) transcription as an independent alphabet check.

======================================================
FILE: wave7/g3-positional-null/REPORT.md
# G3 positional null - REPORT
## Results

## Next test

1. **Richer position model**: five classes (first, second, middle, penultimate,
   last) plus a paragraph-initial flag, generated the same way. If the residual
   persists, position is fully exonerated.
2. **Conditional null on the previous word's class**: draw w_{i+1} from
   P(word | position, suffix class of w_i). This tests whether the residual is
   local class-level agreement (e.g. matching suffix families) or something
   deeper.
3. **Stratum-specific residual analysis** with suffix classes: which
   transitions (e.g. -dy -> qo-, -aiin -> daiin) carry the middle -> middle
   dependence.


======================================================
FILE: wave8/a6-other-voynich/REPORT.md
# A6 - The "other Voynich manuscript" is the Rohonc Codex
## 5. Results

## 8. Next test

1. Obtain the full Cryptologia text (institutional access or author copy) and verify the letter translation, shelfmark and 98 percent claim against it.
2. Request or view the digitized leaf of P 1314, no. 38149 from the Hungarian National Archives and independently compare its signs with Codex pages.
3. Ask an independent paleographer whether the four pages and the Codex could share a single hand.
4. If a Codex transcription exists, run the project's C4 discriminative feature battery on Rohonc as an out-of-family control, side by side with the Voynich, to quantify how much (or little) the two "enigmatic" texts actually resemble each other.
5. Check for published rebuttals once Cryptologia assigns the article a volume/issue.


======================================================
FILE: wave8/d7-f116v-retry/REPORT.md
# D7 f116v retry - REPORT
## Results

## Cautious verdict

- **Supported.** (a) `oror sheey` is the only Voynich-script segment on
  f116v (2 words, 9 glyph slots); everything else is Latin-script
  "Michitonese" (104 glyph slots). (b) On L3 the skeleton `so nim ... mich o`
  is the best-supported reading of the Latin-script words: `so` and `nim`
  each have four supporting readings and `mich`/`o` three to five. (c) The
  Latin word `valde` (Guy) is lexically attested, and `valsch` (ZL) is an
  attested Middle Low German/Dutch word.
- **Not supported.** No complete reading of any line is supported as a whole.
  For L0 and L2 no alternative has independent support: their apparent
  agreements are Stolfi plus the Ninja wiki, which reproduces Stolfi. For L1,
  `michiton oladabas multos ... portas` is the most repeated reading, but its
  two supports are Newbold and a wiki that lists Newbold; `nuchiton` has the
  same weakness against Stolfi. Neither is established.
- **Unresolved.** The L3 word between `nim` and `mich`: `gas` (S1, S2),
  `gaf` (ZL), `geismich` (S2), `geis` (Panofsky). The first two L3 words:
  `val8e/vbrey` (S1, S2) vs `valsch/vbren` (ZL) vs `valsen/ub ren` vs
  `pal8ch/ubven` vs `pals/pbrey`. No dictionary check was spent on them.
- The German reading of L3 ("so nimm ...") is the only interpretation with
  multi-source letter-level support, but the object of `nim` is exactly where
  the sources disagree. Panofsky's "goat's milk" depends on a supplied
  `l` and is not established.

## Next test

Blind independent re-reading of f116v from the Beinecke IIIF scan by at least
two paleographers, with a pre-registered glyph inventory and no access to the
existing readings; then repeat the anchor analysis. Secondarily, check Guy's
and Zandbergen's 1460 German manuscript comparison, which is the only
paleographic argument offered for `valde`.


======================================================
FILE: wave8/h1-line-filling/REPORT.md
# H1 line-filling - REPORT
## Pre-registered predictions and outcome

| # | prediction | outcome |
|---|---|---|
| P1 | register V above the shuffle floor but below observed; pattern PARTIAL at best | V = 0.0171 vs floor 0.0164 (nominally above, practically at floor); pattern rho -0.09 NOT. Confirmed as a negative |
| P2 | every LF variant UNDER-EXPLAINED on S_dep | confirmed (all variants <= 0 bits) |
| P3 | position NMI open between REPRODUCED and UNDER | UNDER-EXPLAINED |
| P4 | h2 REPRODUCED for every variant | confirmed for LF-CUT/OVER/UNI, **refuted** for LF-LEN (OVERSHOOT +0.71) |

## Results

Code: `src/h1lib.py`, `src/analyze.py`, `src/summary.py`; numbers in
`data/results.json`, tables in `data/summary.md`, log `data/analyze.log`.
R = 200 replicates per generator, 99 within-line permutations per replicate
(999 for observed texts).

### 6. Exploratory: carry-over packing (added after the primary results)

The pre-registered per-line rule does not carry the rejected word to the next line. A
real scribe does. `src/explore_carry.py` runs that variant on ZL (200 replicates,
clearly post hoc, not part of the pre-registered decision):

| statistic | observed | carry-over |
|---|---|---|
| register V | 0.1127 | 0.0264 [0.0214, 0.0316] |
| last-vs-middle V | 0.2276 | 0.0204 |
| register NMI | 0.0117 | 0.0007 |
| position NMI (3 cl.) | 0.0106 | 0.0006 |
| S_dep (bits) | 0.1862 | -0.0021 |
| h2 | 2.2047 | 2.2022 |
| mean length first / middle / last | 5.44 / 4.95 / 4.74 | **5.52** / 4.88 / 4.97 |

Carry-over reproduces the observed long line-initial words (5.52 vs 5.44) - the one
feature packing can explain - but still reproduces neither the line-final shortening
(4.97 vs 4.74) nor any other statistic. Its per-suffix ORs are all 0.98-1.03.

## Next test

A generator that reproduces the observed line-final register needs a mechanism that
actively prefers different suffix classes at line end - the observed pattern has no
consistent length direction, so packing cannot produce it. Natural next step: a positional Markov model in which
P(word | position) is estimated from the data and combined with packing - if it
reproduces the register but still not S_dep, the boundary MI is independent of both
position and packing. Complementary: check whether line-final words in the scans are
visibly abbreviated or squeezed (pen mechanics, D5).


======================================================
FILE: wave8/h2-length/REPORT.md
# H2 length control - REPORT
## Results

### 5. Known-answer validation (required before the verdicts are trusted)

| synthetic | expected | word Delta_MI | word Delta_CMI c / e | r c / e | glyph Delta_dep | glyph Delta_CMI e |
|---|---|---|---|---|---|---|
| SYN-LEN | LENGTH ARTIFACT | 0.0103 | -0.0012 / -0.0041 | -0.117 / -0.401 | -0.0001 | -0.0057 |
| SYN-POS-LEN | LENGTH ARTIFACT | 0.0033 | -0.0029 / -0.0035 | -0.900 / -1.079 | -0.0004 | -0.0008 |
| SYN-COPY | NOT LENGTH-MEDIATED | 0.2044 | 0.2407 / 0.2267 | 1.178 / 1.109 | 0.0003 | 0.0188 |

When the dependence is length-mediated by construction, the residual is 0 (Delta_CMI
between -0.006 and 0.000, r <= 0) at both levels; when it is a copy process, r > 1. The
method has the required power and specificity. (Shares are undefined when Delta_MI ~ 0;
the absolute Delta_CMI clause of the rule handles that case.)

## Verdict

**No - the within-line dependency is not a byproduct of word lengths.** At the
glyph-boundary level, conditioning on the exact lengths of the two adjacent words
leaves 0.1595 of the 0.1857 bits in ZL (r = 0.859, p = 0.005): length explains only
14% (7% with coarse classes). The pre-registered thresholds (Delta_CMI <= 0.02 bits
and r <= 0.20) are far from met, IT replicates, and the same holds at the word-identity
level (r = 0.996). The length-suffix association in ZL is real (0.43 bits) but weaker
than in Latin, and adjacent lengths are only weakly chained, so there is neither a
strong channel nor a strong carrier for a length artifact.

## Next test

1. Per-cell residuals: which (Lx, Ly) cells carry the surviving 0.16 bits? A residual
   concentrated in one cell (e.g. short-short) would be a narrower anomaly than a
   uniform one.
2. Condition jointly on (length pair, suffix classes of both words) - B8's class model -
   to find what does carry the dependency, and compare with Latin at matched size.
3. Repeat at matched size: subsample Italian and Latin to ZL's 29k pairs and re-run the
   share, so the cross-corpus comparison is not size-driven.
4. Merge EVA multigraphs into single glyph units and re-run the glyph-level test.


======================================================
FILE: wave8/h3-gc/REPORT.md
# H3 - GC replication of G1 and G3
## Results

## Verdict

**Both Wave 7 verdicts replicate on `GC2a-n.txt` (v101).**

- **G1: NOT POSITION-MEDIATED**, in both variants. Word-level share 0.969
  (GCm) and 0.857 (GCn) against ZL's 0.949; glyph-level share 1.054 / 1.045
  against ZL's 1.053; Delta_CMI 0.146 / 0.118 bits (word) and 0.226 / 0.241
  bits (glyph) against the pre-registered 0.02-bit floor. Position classes
  remove essentially none of GC's within-line dependence.
- **G3: UNDER-EXPLAINED**, in both variants. Observed within-line MI 0.1873
  (GCm) / 0.1924 (GCn) bits against a positional-null mean of -0.0034 /
  -0.0049 bits; the null misses the observed value by 0.1907 / 0.1973 bits,
  19-20 times the 0.01-bit equivalence margin.
- The ZL control reproduces the published numbers of both workstreams
  exactly, so the agreement is a property of the text, not of a
  re-implementation.

Reading: the v101 transcription of the same manuscript shows the same
picture as ZL and IT - the strong within-line word-boundary dependence is not
line mechanics (G1) and cannot be generated by position-specific word choice
(G3). The GC evidence strengthens the ZL/IT conclusions in the only way a
third transcription can: it shows they do not depend on EVA transcription
conventions. It is not independent evidence (same manuscript, same text).

## Next test

1. Recover the published v101 tables from the voynich.nu GIFs (OCR or manual
   entry) and redo G1/G3 with a documented mapping; the ambiguous merges would
   be settled by adjudication against the Yale scans (C6's next test).
2. Five-class positional generator plus paragraph-initial flag (G3's next
   test 1) on GC, to make the positional null as strong as possible.
3. Decompose the residual dependence by mechanism (suffix-class chaining,
   short-range repetition; G1's next test 2) on both ZL and GC and compare the
   decompositions - the strongest available way to use GC as evidence.


======================================================
FILE: wave8/t-audits/REPORT.md
# T01-T03 audits - REPORT
## 0. Summary

| Test | Question | Key result | Verdict | What it changes for the decision matrix |
|---|---|---|---|---|
| T01 | Is S_dep an artefact of the glyph inventory or transcription? | ZL S_dep 0.184 (EVA-greedy), 0.178 (no digraphs), 0.200 (v101 mapped), 0.071 (stroke-minimal with merged edge strokes); IT 0.169 / 0.163 / - / 0.061. All controls pass. | **informative** | K2 stands. The dependency is a whole-glyph phenomenon, not a stroke-level one; it is not a digraph or transcription artefact. No family ranking changes. |
| T02 | Is S_dep explained by position in line? | ZL I(A;B|C) residual 0.201 bits, share of S_dep explained 1.07 (IT 1.08); held-out gain of P(B|C,A) over P(B|C) 0.170 bits/pair (IT 0.157). | **informative** | K2 and K3 are two independent anomalies, not one. The "position grammar collapses K2" route is closed for every family. |
| T15 | Is the anomaly concentrated on lines where ZL and IT disagree? | Agreeing lines: S_dep 0.172; disagreeing: 0.192; ratio 1.12 (99% CI 1.02-1.28), within length buckets at most 0.016 apart. F7b ratio 1.12 (CI 0.90-1.36). | **informative** | Not transcription-fragile: the anomaly is at least as strong on lines both experts read identically. Explanations tied to one reading are excluded. |
| T03 | Is the anomaly uniform across registers and sections? | A/B: S_dep 0.121 vs 0.241, h2 2.30 vs 2.03 (ZL). Sections: S_dep 0.137 (herbal) to 0.281 (biological), F7b 0.021 to 0.106 (astronomical). Pattern "both" in ZL and IT. | **informative** | The anomaly is modulated by register and section; a mechanism must reproduce the modulation, not only a global average. |

All four tests are informative: each either deletes an alternative explanation
of K2/K3 or forces the mechanism search to a narrower target. None of them
requires a change to the constraint set K1-K8; T02 and T15 remove two escape
routes from it, T03 adds modulation as a constraint, T01 confirms K2's units.

---

## 5. Cross-test conclusions

1. **K2 survives its audits.** It is not a digraph artefact (T01), not a
   position artefact (T02), not a ZL-specific reading (T15), and it is
   modulated by register and section (T03).
2. **K2 and K3 are separate constraints.** T02's share is 1.07: position
   grammar cannot be the mechanism of the boundary dependency. Any family
   whose story was "position grammar explains everything" must explain two
   anomalies.
3. **The dependency is a whole-glyph, local phenomenon.** It lives in glyph
   identities (T01's stroke split destroys it), it is present on lines both
   experts read identically (T15), and it is stronger in register B and the
   biological section (T03).
4. **Controls behave.** SYN-COPY 0.35-0.48 across inventories, SYN-IND ~0,
   SYN-POS ~0. The pipelines detect dependence when it exists and report none
   when there is none.


======================================================
FILE: wave9/q1-open-questions/REPORT.md
# REPORT - Q1 open questions: inventory of alxbouchard/voynich-research

======================================================
FILE: wave9/q2-issues/REPORT.md
# REPORT.md - Q2 GitHub issues triage: alxbouchard/voynich-research
## Mapping to our waves (summary)

| PR | Our coverage | Waves/studies |
|---|---|---|
| #1 | Partial | w1 c1-naibbe; w2 c2-solver, e1-bounds; w7 e4-decisive |
| #2 | Covered in substance | w2 e1-bounds; w3 c5-schwartz; w5 b8-neighbors, c7-ciphers; w7 g2, g3 |
| #3 | Partial | w1 c1-naibbe; w2 c2-solver |
| #4 | Partial | w1 c1-naibbe; w2 c2-solver |
| #5 | Partial | w1 c1-naibbe; w2 c2-solver |
| #6 | Partial | w1 e2-lit |
| #7 | Largely covered (MZ, HMM gap) | w2 b6; w5 b8; w7 g1, g2, g3; w8 h1, h2, h3 |
| #8 | Partial | w2 e1-bounds; w3 c4-battery, c5-schwartz; w5 b8, b9, c7; w7 g1, g3; w8 h1, h2 |
| #9 | Not applicable | (documentation; merged) |

