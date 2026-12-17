# Q23 - Fragment table: what would restore a plaintext?

**Wave 13 / q23-fragment-table** - Voynich assault, 2026-12-16. Pre-registration: [PRE-REGISTRATION.md](PRE-REGISTRATION.md). Code: `src/analyze.py`, parser `src/ivtff.py` (copied from wave1/b1-corpus). Outputs: `data/*.csv`, `data/summary.json`.

## Résumé (French abstract)

La question Q23 (étude 140 du dépôt Codex : une dictée où chaque modèle contient un blanc) demande ce qui pourrait restituer un texte clair, puisque la recette perd de l'information par construction. Nous montrons formellement que la chaîne mots -> appels (première voyelle écrite, s final) -> modèles -> sortie est à perte et que toute reconstruction, même parfaite, plafonne à l'information de l'appel. Sur le témoin latin (Pline, 8 999 mots), l'appel seul ne restitue exactement que 10,4 % des mots (19,4 % des mots de type connu), et quatre schémas de surface atteignent 10,15 bits/mot pour 89,7 % (types connus), soit presque l'orthographe complète. Sur le Voynich (38 983 mots), l'appel ne porte que 1,98 bit/mot et laisse en moyenne 2 644 types concurrents par jeton : la table de fragments ne peut pas restituer un texte clair ; il faudrait un autre canal, un texte parallèle aligné ou un modèle génératif beaucoup plus riche.

## 1. Question and source

**Q23 (S140), repo state `open`.** "The recipe loses information by construction; deducing a fragment table does not restore a plaintext - what would?"
Source: `docs/PISTES.md`, entry "Apres l'etude 140" (2026-12-15), cross-referenced in our `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`.

Underlying study: `research/2026-12-15-dictee-des-blancs/` (`RAPPORT.md`, `PROTOCOLE.md`) of `alxbouchard/voynich-research`. Its recipe: a reader announces the first written vowel of a word and whether it ends in `s`; a scribe writes for each call a memorised model containing an interior space; models are concatenated. Study 140 proved that this recipe needs at least 87 models for the 148 spaces of f114v and at least 1137 models for one common table over 937 lines. Its protocol itself notes that even with the right table "il ne resterait qu'une voyelle et un indicateur par mot, avec perte du reste".

## 2. Formal answer

Let W be the plaintext word sequence, C the call sequence, M the model sequence and O the written output. The recipe is the Markov chain

```
W -> C -> M -> O
```

with C a deterministic lossy map of W, M a function of C given a table, and O a concatenation of M. By the data-processing inequality,

```
I(W; O) <= I(W; C) = H(C)        (because C is deterministic from W)
```

Three consequences hold independently of any measurement:

1. Recovering the fragment table and the segmentation recovers M, and at best C. It cannot recover more than the call sequence.
2. The call sequence is a many-to-one image of W. Every word with the same first vowel and the same final-s status is indistinguishable to the recipe.
3. Restoring a plaintext therefore requires information that is not in O: a richer channel, an external anchor (parallel text, crib, gloss), or a different generative hypothesis. A better fragment table is not enough.

The rest of this report quantifies each term.

## 3. Data

| Corpus | Source | Tokens | Types |
|---|---|---:|---:|
| Voynich | `ZL3b-n.txt` (EVA), shared read-only | 38,983 | 8,164 |
| Voynich, prose-only sensitivity (lines with >= 3 tokens) | same | 37,615 | 7,637 |
| Latin control | `nathist_book16.txt` (Pliny, Naturalis Historia XVI), the Codex protocol's control text | 8,999 | 4,177 |

The Voynich corpus pools prose and labels; the prose-only sensitivity is reported because labels are short and could bias the call distribution (it does not change any conclusion). The Latin text was tokenised with `[a-z]+` on lowercased text; the Voynich with the project's IVTFF parser (uncertain readings take the primary option, non-letters are stripped, empty tokens dropped).

## 4. Method

All channels were defined before the first run (see PRE-REGISTRATION.md):

- `phi1(w)` = (first vowel in {a,e,i,o,u} or none, ends with s) - the recipe's call;
- `phi1y` = same with y as a vowel (sensitivity);
- `phi2(w)` = (last vowel, first consonant after it);
- `phi3(w)` = (first letter, last letter);
- `phi4(w)` = (length bucket, second letter);
- `phi0(w)` = w (positive control, lossless);
- `phirand(w)` = random class among 10, independent of w, seed 42 (negative control).

Metrics: empirical call entropy H(C) in bits/word; token-weighted mean number of competing word types per call; fraction of tokens in a class with >= 2 types; exact word recovery on held-out halves (train on one half, evaluate on the other, average both directions) with a unigram call model and with an oracle previous-word context. Two recovery figures are reported: **open vocabulary** (every held-out token, unknown types included) and **seen types** (only tokens whose type occurred in the training half; added as a diagnostic after the first run to separate channel ambiguity from out-of-vocabulary loss). Segmentation was tested on 600 lines generated from Latin with the exact 10-model Codex table, counting parsings by dynamic programming, plus a Sardinas-Patterson unique-decipherability check.

## 5. Results

### 5.1 The recipe is a ~3-bit channel for a ~10.8-bit word

| Channel | H(C) bits/word (Latin) | Recovery, open vocab | Recovery, seen types |
|---|---:|---:|---:|
| `phi1` (recipe call) | 2.98 | 10.4% | 19.4% |
| `phi1+phi2` | 6.46 | 26.9% | 50.0% |
| `phi1+phi2+phi3` | 8.89 | 39.0% | 72.6% |
| `phi1+phi2+phi3+phi4` | 10.15 | 48.2% | 89.7% |
| `phi0` (full word) | 10.77 | 53.7% | 100% |
| `phirand` | 3.32 | 3.8% | 7.1% |

Empirical word entropy of the Latin control: H(W) = 10.77 bits. The recipe's call keeps H(C) = 2.98 bits, so the residual uncertainty is **H(W|C) = 7.79 bits per word**. On Voynich, H(W) = 10.41 and H(C) = 1.98, residual **8.43 bits per word**. These are plug-in estimates of empirical entropies (see limitations).

The oracle previous-word context does **not** improve recovery at this data size: 9.9% vs 10.4% (open), 18.5% vs 19.4% (seen). The most frequent Latin word alone reaches 3.92%, so the random control (3.8%) is at the chance baseline.

### 5.2 On the Voynich the call is even weaker than on Latin

- H(phi1) = **1.98 bits** on Voynich vs 2.98 on Latin (phi1y: 2.11 vs 3.01).
- Token-weighted mean competing types: **2,644** on Voynich vs 582 on Latin; 100% of tokens sit in a class with >= 2 types in both corpora.
- The top call ('o', no final s) covers **18,974 tokens (48.7%)** with 4,069 distinct types; the top five calls cover 97.7% of tokens.
- Prose-only sensitivity: H = 1.98 bits, 2,443 mean types per token - identical conclusion.

So the manuscript is not an easier case than the control: the recipe retains fewer bits and leaves more competitors.

### 5.3 Segmentation is not the bottleneck for the Codex table

The 10-model table of the protocol is **uniquely decipherable** (Sardinas-Patterson returns true). On 600 generated lines (300 at 10 calls, 300 at 14 calls):

- fraction of lines with >= 2 parsings: **0.0**;
- median and maximum parsings: **1**;
- number of distinct call sequences among parsings: **1** (50 small lines checked exactly).

The prefix-free relabelling control behaves the same (0 ambiguous lines). The pre-registered expectation of >= 25% ambiguous lines was **wrong**: with this table, a reader who knows the table recovers the model sequence exactly. The whole loss is therefore in C, not in the segmentation.

### 5.4 A lexicon or a simple language model does not restore the text

Aligned-prefix crib experiment on Latin (exploratory): the first K words are revealed, the rest is predicted from the call plus the crib.

| Crib words K | Lexicon only | Aligned bigram, oracle context |
|---:|---:|---:|
| 100 | 7.6% | 7.4% |
| 500 | 9.2% | 8.9% |
| 1,000 | 9.6% | 9.2% |
| 2,000 | 9.7% | 9.6% |
| 4,000 | 10.4% | 10.4% |
| 6,000 | 10.4% | 10.6% |

Even after seeing two thirds of the text, a lexicon and a bigram recover barely 10% of the remaining words: knowing more words also adds more competitors to each call. This is a lower bound on what a better language model could do, not a proof that no aligned parallel text helps.

## 6. Pre-registered outcomes

| ID | Statement | Outcome |
|---|---|---|
| H1 | Latin recovery from `phi1` <= 20% | **Supported**: 10.4% open, 19.4% seen |
| H2 | Context keeps recovery <= 50% | **Supported**: 9.9% / 18.5% |
| H3 | >= 25% of lines ambiguous with the Codex table; 0 with a prefix-free table; call recovery unchanged | **First clause refuted** (0%), other two supported; the table is uniquely decipherable |
| H4 | Voynich mean class size >= Latin | **Supported**: 2,644 >= 582 |
| H5 | `phi1+phi2` leaves >= 50% tokens multi-type and recovery <= 60% | **Supported**: 94.8% multi-type, 26.9% recovery (mean 63.7 competing types per token) |

Controls: `phi0` gives 100% on seen types (the literal 100% over all tokens is refuted: 53.7%, because 46.7% of held-out tokens are unseen types - an OOV effect, not a channel effect). `phirand` gives 3.8% against a 3.92% most-frequent baseline (within 1 point), and no context gain over the previous-word-only model (3.3% vs 3.9%). A shuffled-word control leaves unigram recovery unchanged (10.9%) and gives no context gain either (8.9% vs 10.9%).

## 7. What would restore a plaintext

The measurements translate the question into a budget: the call keeps 2-3 bits of a ~10.8-bit word, so roughly **7.8-8.4 bits per word must come from somewhere else**. The tested routes:

1. **A richer encoding.** Four independent surface sketches reach 10.15 bits and 89.7% recovery on seen types - essentially full spelling, not a fragment table. The k-channel curve (10.4% -> 26.9% -> 39.0% -> 48.2% open) shows that partial sketches help smoothly but only a channel close to the full word reaches the 90% criterion. This is the quantitative meaning of "the table would have to encode more than one vowel and one indicator".
2. **An aligned external text.** A lexicon alone saturates near 10% (5.4). What is needed is not more word types but *aligned* data - a bilingual or a passage whose content is known - plus a language model strong enough to exploit it. Each aligned word removes the ambiguity of exactly that token; a glossary of all types would be needed to remove it everywhere.
3. **A different generative hypothesis.** If the models encode syllables, letters or whole words rather than a call, the chain is different and the loss can be smaller; the `phi0` control is the lossless extreme (100%).
4. **Image evidence.** Pen-lift or stroke boundaries can only recover the model segmentation. For the Codex table that segmentation is already unique (5.3), so image evidence adds ~0 bits to this recipe. It would matter only for a different, ambiguous table.

Within the dictation hypothesis, **no purely internal deduction can restore the plaintext**: the best possible reader obtains the call sequence, a phonetic skeleton whose exact-word recovery ceiling on the Latin control is 19.4% (seen types) even with an oracle unigram model and the true call key.

## 8. Image data that would be needed (if the question is pursued physically)

To test the gesture-level version one would need: (i) full-resolution colour IIIF scans of the relevant folios (Yale Beinecke MS 408: f114v, f2r, f38v, f75r, f108v, f107r) at native resolution; (ii) raking-light or multi-spectral/IR images in which pen lifts and ink-deposit boundaries are visible (ordinary colour scans are usually insufficient); (iii) expert annotation of model boundaries on >= 100 lines to calibrate any automatic detector; (iv) an agreed convention for what counts as a model boundary. Even with all four, the yield is bounded by 5.3: segmentation, not content. This subagent did not inspect any image; the statement is a scope description, not a result.

## 9. Limitations

- Empirical entropies are plug-in estimates and are biased (downward for true entropy with sparse types); the bits-per-word figures are indicative, not exact.
- The Latin control is a single author and genre (Pliny); another language or author could shift the absolute recovery values, though not the data-processing bound.
- The bigram crib experiment is a weak language model; the near-flat curve is a lower bound on what a long-context model could extract from aligned data.
- The open-vocabulary metric conflates channel ambiguity with OOV; the seen-type metric is a post-hoc diagnostic, not a pre-registered endpoint.
- The Voynich analysis uses one edition (ZL3b); the IT2a edition was not replayed, and the call map treats EVA letters as written signs without claiming any phonetic value.
- No word of the Voynich has a verified meaning, so no word-level recovery can be measured there; only ambiguity is measurable.

## 10. Next test

Pre-registered follow-up: train a long-context (>= 5-gram) language model on the Latin control, feed it the call sequence of held-out text, and compare its exact recovery with the bigram ceiling. If it stays far below 90%, the dictation recipe is non-invertible without external anchors; if it crosses 90%, the required model size becomes the operational answer to Q23. A second test would apply the same protocol to a genuinely bilingual control (encode one language, decode with a model of another) to measure how much aligned side information is worth.

## Reproduction

```bash
cd wave13/q23-fragment-table/src
python3 analyze.py
```

Outputs: `data/channels.csv`, `data/recovery_latin.csv`, `data/controls.csv`, `data/segmentation.csv`, `data/crib.csv`, `data/voynich_calls.csv`, `data/summary.json`.
