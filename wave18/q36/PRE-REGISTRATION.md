# PRE-REGISTRATION - Q36: verifiable constraints of the S127 hypothesis

Workstream Q36, wave 18, Voynich assault, 2026-12-16/17. Folder: wave18/q36/.
Written before any statistic of this workstream was computed.
Source of the question: Codex repo `docs/PISTES.md` ("Après l'étude 127") and
`research/2026-12-15-ordre-des-mots/RAPPORT.md` (S127). Our prior work: wave5/c7-ciphers, wave6/f0-matrix.

## Hypothesis under test (H)

The S127 calibrated model, restated: the manuscript is a natural-language text
(22 letters, words in order, the file's word segmentation = the plaintext's)
written by a scribe who uses 34 signs, where 12 letters have two spellings chosen
at random per occasion, and who then scrambles the letters uniformly at random
inside each word; every sign keeps a single value.

## Constraints imposed by H, stated without knowing the language

Let a word be a sequence of signs; let `bag(w)` be its multiset of signs (the
"bag channel"), and let `surf` be the observed text.

- **C1 (within-word exchangeability).** H factors as: observed = shuffle(plaintext)
  with an independent uniform within-word shuffle. For every statistic T that is
  not invariant under within-word permutation, the observed text must be a
  typical draw of its own within-word shuffle ensemble, because
  shuffle(observed) has the same distribution as shuffle(plaintext). No order
  information may exist beyond the bag channel.
- **C2a (bag channel = plaintext).** `bag` refines the plaintext word sequence
  (each letter may split into two signs). For any dependence measure T that
  cannot increase under refinement, T(bag) >= T(plaintext). In particular the
  Markov gain G and the lag-1 word MI satisfy G(bag) >= G(plaintext) and
  I(bag) >= I(plaintext); and since bag is a function of the surface,
  G(bag) <= G(surface).
- **C2b (anagram identity).** Two word forms with the same bag are the same
  plaintext word, hence interchangeable in context: their next-word
  distributions must be identical.
- **C3 (homophone exchangeability).** The two signs of one letter are
  exchangeable: identical conditional distributions given the underlying word,
  position and context. Testing this needs the key.
- **C4 (word order and direction).** The bag sequence carries the plaintext's
  order statistics, including its direction asymmetry (Hebrew is RTL).
- **C5 (length and inventory).** Sign length = letter length + homophone extras;
  the sign inventory partitions into at most 22 classes of size at most 2 with
  equal within-class distributions. Weakly constraining alone.

H predicts: C1 not rejected, C2a not rejected, C2b not rejected; C3-C5 are
consequences that cannot be independently verified from text alone without a key
(C3) or a reference model (C4).

## Corpora (read-only)

- Targets: ZL (tokens_zl.jsonl, b1-corpus), IT (tokens_it.jsonl); GC
  (tokens_gc.jsonl) only for C1, as its alphabet is not EVA-comparable.
- Language controls: HEBREW = Genesis (Sefaria, Masoretic; HTML tags, niqqud and
  cantillation stripped, final forms merged to the 22 letters, maqaf splits
  words), LATIN = Caesar, Gutenberg #218, ITALIAN = Manzoni, Gutenberg #45334.
- Preprocessing: tokens matching `^[a-z]+$` (EVA/Latin/Italian) or Hebrew
  letters only; lines independent; EVA glyph units = C7 greedy split
  (cth ckh cph cfh ch sh, else character); Latin/Italian/Hebrew units =
  characters. Bag form: glyph units sorted lexicographically.
- Size matching (secondary check only): first 15,000 tokens of each corpus,
  line-aligned.

## Tests and decision rules

- **T1 = C1.** Statistics: h2 (within-word H(g_{i+1}|g_i), plug-in bits),
  F7b (position NMI with class = last glyph, C7 definition), F4raw (raw
  within-line boundary MI I(last glyph of w_i; first glyph of w_{i+1})).
  Ensemble: 200 within-word shuffles (seed 20261217), preserving line and word
  lengths. Two-sided Monte Carlo p = (1 + #{|T_b - mean| >= |T_obs - mean|})/201.
  **C1 is rejected for a corpus if p <= 0.01 for at least 2 of the 3 statistics.**
  Calibration controls: SYNSHUF = one shuffle of ZL (exactly an H output) must
  NOT be rejected; if it is, T1 is declared invalid. LATIN, ITALIAN, HEBREW are
  run to show what a real language does.
- **T2 = C2a.** G with the b8 exp1 pipeline (5-fold CV over lines, vocabulary
  count >= 2, interpolated bigram, lambda tuned on 20% inner validation; copied
  from wave5/b8-neighbors with attribution) on surface and bag sequences.
  **C2a is rejected if G_bag(ZL) < 0.5 * min(G_surface(HEBREW), G_surface(LATIN),
  G_surface(ITALIAN)) and that minimum is >= 0.15 bits.** Secondary: raw lag-1
  within-line word MI I (no permutation correction), same rule against the
  language controls, with the same 0.5 factor.
- **T3 = C2b.** Classes = bags with >= 60 tokens and >= 2 distinct forms.
  Vocabulary for the next word: words with count >= 5, else OTHER; line-final
  tokens dropped. Statistic T = sum over classes of the plug-in I(form; next
  word). Null: 199 permutations of the next-word sequence inside each class.
  z = (T_obs - mean)/sd. **C2b is rejected if z >= 3 in ZL** (replication
  required in IT for the verdict to be final).
- **T4 = C3.** Not testable from text alone without an independently justified
  key. Documented, not scored: S127's key search is the only operational version
  and its key failed all three pre-registered predictions on the held-out 23
  faces. A necessary condition, IF a key is proposed, is that swapping homophone
  labels leaves the likelihood unchanged and that paired signs have identical
  positional and contextual profiles.
- **T5 = C4.** The direction test needs the reference language model of S127's
  second program; without it only C2a's order statistics are testable. Stated,
  not scored.
- **T6 = C5.** Weak; descriptive only (mean word length in units), not scored.

## Reporting rules

Every statistic is reported for ZL, IT and all controls, whatever its value.
Negatives are reported as results. The final verdict distinguishes: constraints
rejected (with effect sizes), constraints that survive, and constraints that
cannot be tested from text alone (with exactly what is missing). No word is
assigned a meaning anywhere.

## Files

PRE-REGISTRATION.md (this file); REPORT.md; src/ (code); data/ (Hebrew control,
JSON results, logs).
