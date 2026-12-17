# Q41 · Can a free-rearrangement reading predict word correspondences without sign order or a post-hoc direction?

**Workstream Q41, wave 10, 2026-12-16. No decipherment, no translation.**
This report answers an open question left by the Codex-built project
[alxbouchard/voynich-research](https://github.com/alxbouchard/voynich-research)
after its study 120. Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md),
written before any multiset statistic was computed on the manuscript.

## Résumé (français)

Le projet parallèle laisse ouverte la question Q41 : une vraie lecture par
réarrangement libre doit prédire des correspondances entre mots sans utiliser
l'ordre interne des signes ni choisir le sens de lecture après coup. Je montre
que ces deux clauses n'en font qu'une : l'unique contenu d'un mot sous
réarrangement libre est son multiensemble de signes, et l'inversion d'un mot
conserve ce multiensemble. Sans clé spécifiée, une telle lecture ne prédit donc
que l'égalité des multiensembles. Sur un chiffrement par anagramme réel, cette
prédiction est excellente (précision 0,95-0,99, rappel 1,0 si la clé est
bijective), mais le rappel tombe à 0,32-0,37 dès qu'il y a des homophones et des
signes muets. Sur le manuscrit, les membres d'une même classe de multiensemble ne
se comportent pas comme un seul mot : leur similarité de contexte (0,100 en ZL,
0,106 en IT, 0,067 en GC) n'est pas fiablement supérieure à celle de paires
aléatoires appariées (0,087 / 0,082 / 0,092 ; p = 0,105 / 0,033 / 0,958) et reste
loin du plafond d'un même mot (0,188 / 0,175 / 0,171). Conclusion : en l'absence
de clé explicite, une lecture par réarrangement libre ne satisfait pas Q41 sur ce
corpus.

## 1. Question and source

From docs/PISTES.md of the Codex repo, section "Après l'étude 120":
"Une vraie lecture sous réarrangement libre doit prédire les correspondances
entre mots sans utiliser leur ordre interne ni choisir le sens après coup."
It is entry Q41 of our OPEN_QUESTIONS_MAP.md ("S120: a true reading under free
rearrangement must predict word correspondences without using internal order or
choosing direction after the fact").

Study 120 itself (research/2026-12-14-ordre-des-signes/RAPPORT.md) tested one
precise rearrangement model, a single alphabet-circle pass with a stable key, and
excluded it even granting 20% null signs and 20% of the text for one letter.
Its conclusion says: "Ces résultats n'écartent ni une langue ni toutes les
transpositions." Q41 asks what the remaining, freer anagram readings would owe us
to count as readings.

Related prior work in the same repo: research/2026-12-15-transposition/ (fixed
orders and an anagram solver on sorted letters; Voynich 3.4-4.1 bits vs 2.6-2.8
for true messages, with a Timm-Schinner generator doing as well as the Voynich).

## 2. Restatement

A free-rearrangement reading of a text is a pair (phi, pi): a key phi mapping each
sign to a plaintext letter (many-to-one allowed, empty output for null signs) and,
for every token t, a permutation pi_t of its signs. The reading assigns to t the
plaintext letter multiset phi(m(t)), where m(t) is the sorted tuple of signs of t.
Three consequences, proved in Section 5.1:

- **(C1) Order-free.** The reading's output depends only on m(t).
- **(C2) Direction-free.** Reversal preserves m(t), so direction is never needed
  and a direction chosen after seeing data cannot add evidence. Q41's two clauses
  are one requirement: evaluate only order-invariant statistics.
- **(C3) Key-free prediction.** Without a specified phi the only forced
  correspondences are between equal multisets. Any prediction between different
  multisets uses phi or a language model, not free rearrangement alone.

Operational question executed here: *does the multiset partition of the text
predict word identity above chance, and is that prediction non-trivial on a real
anagram cipher?* Three necessary conditions: identifiability (I), consistency (S),
power (P).

## 3. Data

| Source | Tokens (P0, clean) | Types | Sign characters | Mean length |
|---|---:|---:|---:|---:|
| ZL3b (EVA) | 33,698 | 6,812 | 25 | 4.99 |
| IT2a (EVA-T) | 33,383 | 6,892 | 21 | 5.07 |
| GC2a (v101) | 35,151 | 8,025 | 69 code points | 3.87 |

P0 = loci tagged P0; tokens containing '?', '@', '{', '}', apostrophe or '*' are
excluded (the robustness pass keeps all clean tokens). Units are characters for
EVA and code points for v101, applied identically to every text. Latin (Caesar,
20,547 words, wave2/e1-bounds) and Italian (wave3/c4-battery) serve as plaintext
references and as the base of the synthetic anagram ciphers.

Controls (seed 41, first 20,000 tokens each for the structure comparisons):
- **Ana-1**: bijective key, letters uniformly permuted inside each word.
- **Ana-2**: homophones for the 6 most frequent letters, nulls (p = 0.15), free permutation.
- **Ana-3**: Ana-2 plus 1% sign substitution.
- **Rand**: Ana-1 signs resampled without replacement (keeps word lengths and the
  global sign frequencies, destroys word content); truth labels stay at their
  token positions.

## 4. Methods (all pre-registered)

- **B1. Class structure.** Group word types by m(t). Report compression
  (classes/types), token-weighted class size, share of tokens in multi-type
  classes, largest class.
- **B1b. Concentration.** Mean share of a multi-type class held by its most
  frequent spelling.
- **B2. Correspondence power** (controls only, truth known). Predicted
  equivalence: multiset equality (M), exact type (T, uses order), type up to
  reversal (D, direction chosen per word after the fact). Pairwise precision and
  recall are computed exactly from the contingency table between predicted class
  and true plaintext word, with V-measure.
- **B3. Context consistency.** For type pairs in one multiset class (each type at
  least 10 tokens, class at most 6 types), cosine of next-word and previous-word
  profiles (average of the two). References: SELF (split-half of one type),
  RAND (frequency-decile-matched pairs from different classes), OVER (same
  length, sign-set Jaccard at least 0.8, different multiset). Primary test: a
  stratum-preserving permutation, 2,000 draws.
- **B4. Direction and order.** Full-reversal invariance checks; prefix-agreement
  inflation when direction is chosen per word.

Pre-registered gates:
- **Power gate**: Ana-1 Latin, M: V-measure at least 0.30 and precision at least 0.50.
- **Consistency gate**: ZL candidate mean above RAND with p < 0.01 and at least
  halfway from RAND to SELF; IT and GC candidate above RAND with p < 0.05.
- **Decision**: negative if the power gate passes and the consistency gate fails
  in ZL or does not replicate in IT/GC; positive if both pass everywhere.

## 5. Results

### 5.1 What a free-rearrangement reading can and cannot predict (formal)

For a token t, m(t) is invariant under any permutation of its signs, hence under
reversal (C2). If phi(m(t)) is the reading's output, then m(t) = m(t') implies
equal output for every key phi (C3). Therefore the finest key-free prediction
available to any free-rearrangement reading is exactly the multiset partition,
and no direction choice can change it. This part needs no data and no statistics;
the numerical checks in Section 5.5 confirm the invariance exactly.

### 5.2 Multiset structure (B1, B1b)

| Text | Types | Classes | Compression | Token-weighted class size | Tokens in multi-type classes | Max class |
|---|---:|---:|---:|---:|---:|---:|
| Manuscript ZL | 6,812 | 5,134 | 0.754 | 1.98 | 50.7% | 12 |
| Manuscript IT | 6,892 | 5,154 | 0.748 | 2.04 | 52.7% | 12 |
| Manuscript GC | 8,025 | 6,816 | 0.849 | 1.55 | 35.6% | 7 |
| Plain Latin | 5,608 | 5,503 | 0.981 | 1.06 | 5.3% | 3 |
| Ana-1 Latin | 14,285 | 5,503 | 0.385 | 9.84 | 82.2% | 101 |
| Ana-2 Latin | 16,177 | 9,800 | 0.606 | 4.41 | 61.9% | 48 |
| Rand Latin | 17,024 | 15,071 | 0.885 | 1.45 | 29.2% | 7 |
| Plain Italian | 5,864 | 5,600 | 0.955 | 1.19 | 17.7% | 5 |
| Ana-1 Italian | 11,280 | 5,600 | 0.497 | 5.11 | 70.8% | 68 |
| Ana-2 Italian | 13,130 | 8,869 | 0.676 | 3.01 | 56.0% | 37 |
| Rand Italian | 13,762 | 11,580 | 0.841 | 1.64 | 37.0% | 7 |

Controls are on 20,000 tokens; the manuscript on all P0 tokens.

**Concentration (B1b), mean top-spelling share of multi-type classes**: ZL 0.627,
IT 0.633, GC 0.650; plain Latin 0.658, Ana-1 Latin 0.346, Ana-2 Latin 0.388, Rand
Latin 0.477; plain Italian 0.658, Ana-1 Italian 0.377, Ana-2 Italian 0.410, Rand
Italian 0.471.

Reading: the manuscript's anagram classes are dominated by one spelling, close to
natural plaintext and far from a genuinely free permutation, where the same word
spreads over many arrangements. The largest multi-type class in ZL is ol (515 tokens)
plus lo (20); chedy (479) plus dchey (16) plus yched (2). Whatever "free
rearrangement" means for this text, it is not visibly exercised.

### 5.3 Correspondence power on real anagram ciphers (B2)

Precision (P), recall (R) and V-measure (V) of the predicted word equivalence
against the true plaintext word, 20,000 tokens:

| Control | M multiset (V, P, R) | T exact type (V, P, R) | D up to reversal (V, P, R) |
|---|---|---|---|
| Ana-1 Latin | 0.998, 0.986, 1.000 | 0.907, 0.993, 0.348 | 0.919, 0.993, 0.681 |
| Ana-2 Latin | 0.934, 0.990, 0.320 | 0.884, 0.997, 0.105 | 0.888, 0.998, 0.153 |
| Ana-1 Italian | 0.995, 0.951, 1.000 | 0.930, 0.965, 0.658 | 0.945, 0.947, 0.865 |
| Ana-2 Italian | 0.935, 0.952, 0.367 | 0.896, 0.966, 0.246 | 0.902, 0.956, 0.286 |
| Rand Latin | 0.831, 0.106, 0.008 | 0.841, 0.122, 0.004 | 0.839, 0.112, 0.007 |
| Rand Italian | 0.794, 0.199, 0.037 | 0.810, 0.225, 0.035 | 0.805, 0.203, 0.037 |

Three facts matter:
1. The **power gate passes**: on a real anagram cipher the order-free prediction
   is excellent (V 0.998, P 0.986), far above the random-multiset null.
2. Ignoring sign order **does not hurt**: M beats T on recall everywhere (1.000
   vs 0.348; 0.367 vs 0.246) at equal precision. Q41's "without internal order"
   clause is not what limits a reading.
3. **Homophones and nulls** are what limits it: recall falls from 1.000 to 0.320
   (Latin) and from 1.000 to 0.367 (Italian).
4. Allowing a **post-hoc direction choice** (D) nearly doubles recall over T
   (0.348 to 0.681 in Latin, 0.658 to 0.865 in Italian): direction freedom buys a
   large apparent gain without any new evidence, which is exactly why Q41 forbids
   it.

Note that with a bijective key the multiset partition of the cipher equals that
of the plaintext, so M's scores are identical for plaintext and Ana-1. Natural
language has almost no multiset ambiguity (compression 0.96-0.98); the
manuscript has much more (0.75-0.85). If the manuscript is a natural language
under free rearrangement, its key therefore cannot be close to bijective: it
must merge many signs (homophones) or use nulls. But those are precisely the
keys under which correspondence recall collapses to about a third.

### 5.4 Context consistency of the manuscript's classes (B3)

Cosine similarity of context profiles (mean):

| Text | Candidates | SELF | RAND | OVER | Permutation p |
|---|---:|---:|---:|---:|---:|
| Manuscript ZL | 0.100 (n=40) | 0.188 | 0.087 | 0.106 | 0.105 |
| Manuscript IT | 0.106 (n=39) | 0.175 | 0.082 | 0.080 | 0.033 |
| Manuscript GC | 0.067 (n=17) | 0.171 | 0.092 | 0.071 | 0.958 |
| Shuffled ZL | 0.088 | 0.108 | 0.100 | 0.121 | 0.818 |
| Shuffled IT | 0.111 | 0.099 | 0.097 | 0.111 | 0.097 |
| Shuffled GC | 0.070 | 0.098 | 0.114 | 0.081 | 0.996 |
| Ana-1 Latin | 0.079 (n=100) | 0.064 | 0.031 | - | 0.0005 |
| Rand Latin | 0.001 (n=26) | 0.000 | 0.015 | - | 0.72 |
| Ana-1 Italian | 0.136 (n=141) | 0.145 | 0.063 | - | 0.0005 |
| Rand Italian | 0.010 (n=35) | 0.010 | 0.021 | - | 0.54 |

Calibration: the statistic passes clearly on true anagram ciphers and fails on
random multisets. On the manuscript it fails: ZL p = 0.105 and candidate 0.100 is
below the pre-registered midpoint 0.136; GC is at chance or below; IT passes its replication
clause (p = 0.033) but with a small effect, only 45% of the way from RAND to SELF.
In ZL the anagram mates (0.100) are no more similar than sign-overlap-matched
non-anagrams (0.106),
so even the weak effect is not specific to multiset equality. Individual pairs
range from 0.380 (cthol/tchol) to 0.000 (daly/aldy); chedy/dchey scores 0.026.

Robustness (all clean tokens, 500 permutations): ZL 0.100 vs 0.081, p = 0.026;
IT 0.092 vs 0.078, p = 0.074; GC 0.068 vs 0.085, p = 0.832. The conclusion does
not depend on the P0 filter.

### 5.5 Direction and order hazards (B4)

- Multiset identity under reversal holds for every token in all three
  transcriptions; class statistics are exactly equal under full reversal; the
  candidate-pair similarities are identical to 0.0 absolute difference. Our test
  cannot choose a direction after the fact, by construction.
- Prefix agreement, mean LCP over 200,000 random word pairs: ZL 0.238 in a fixed
  direction, 0.637 if the direction may be chosen per word (x2.68); IT 0.245 to
  0.654 (x2.66); GC 0.162 to 0.448 (x2.76). A direction choice after the fact
  multiplies apparent order agreement by about 2.7 on the manuscript.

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

## 7. Limitations

- The context test uses only 40, 39 and 17 candidate pairs and ±1-word profiles;
  its power to detect a real but small effect is low. The effect size it bounds
  is small (at most a few points of cosine) rather than zero.
- The SELF ceiling is computed on types with at least 20 tokens while candidates
  have at least 10; the pre-registered midpoint formula is a heuristic, not a
  model of reliability.
- Units are characters for EVA: multi-character glyphs are split, which makes
  multisets finer and could create or remove anagram classes at the margin. The
  v101 transcription (GC), with a genuinely different inventory, gives the same
  qualitative verdict.
- The synthetic anagram ciphers are built by us; their homophone/null rates are
  choices (documented, not fitted). They represent plausible anagram ciphers,
  not any specific historical cipher.
- Class-structure comparisons are confounded by type-token structure: a cipher
  that permutes every token inflates the type vocabulary, so token-weighted
  class sizes are not directly comparable across texts with different type
  counts. The token-level partition scores in B2 do not have this problem.
- No key is searched here. We test whether the key-free content of the reading
  can predict correspondences, not whether some key exists.

## 8. Next test

Give the reading a key: fit phi on one part of the text with an explicit
language model, using only order-free evidence, then predict word correspondences
on a held-out passage and score them against a plaintext-independent criterion
(e.g., next-word likelihood of the decoded text). The same test should first be
required to recover a planted anagram cipher and to abstain on Rand. Until such
a reading is specified and passes that held-out test, free rearrangement remains
a family of unfalsifiable readings.

## 9. Reproduction

All files are in this folder. Scripts: src/extract.py (token extraction from the
three IVTFF files), src/b1_structure.py, src/b1b_concentration.py, src/b2_power.py,
src/b3_consistency.py, src/b4_direction.py, src/b5_robustness.py. Results:
data/b1_structure.json, data/b1b_concentration.json, data/b2_power.json,
data/b3_consistency.json, data/b4_direction.json, data/b5_robustness.json.
Run from this folder with python3 -B src/<script>.py. Seeds are fixed (41 for the
cipher and matching, 7 for the shuffled manuscript). Codex sources consulted are
kept in data/codex-src/.
