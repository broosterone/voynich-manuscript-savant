# P position-key retry - PRE-REGISTRATION

Workstream P (position-key solver), **retry**, wave 12, Voynich assault, 2026-12-16.
Folder: `wave12/p-position-key-retry/`. Written before any solver statistic of this
workstream was computed.

## 0. Provenance and prior work

- **Source idea.** PR #8 of `alxbouchard/voynich-research` (entry in
  `docs/VEILLE_2026-12.md` about the external `JF10R/voynich` project). The
  position-dependent-key family appears there as `exp15`'s "Alberti a 4 registres +
  Volvelle a 17 phases": a substitution whose key changes with position. The PR reports
  `0` validated candidate on ZL/IT above its null witness.
- **Prior attempt here.** `wave11/p-position-key-solver/` left a pre-registration for a
  statistical detector but no report and no results. This retry is narrower and
  known-answer-first: first prove that a solver *can* recover a known position key on a
  synthetic control; only then touch ZL.
- I have read the wave11 pre-registration, PR #8, the shared corpora and their shapes
  (word counts, word-length histogram). No solver statistic of this workstream existed
  before this file.

## 1. Question

Can a per-position Caesar key (the shift depends on the letter's position inside the
word) be recovered from ciphertext alone by frequency/EM? **If and only if** a
known-answer control passes, apply the same solver to ZL and report.

## 2. Data (read-only inputs)

| corpus | path | use |
|---|---|---|
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218) | control plaintext and language model |
| ZL | `wave1/b1-corpus/data/tokens_zl.jsonl` | conditional stage only |

Preprocessing, fixed in advance:

- **LATIN**: lowercase; words = maximal runs of `a-z`. 20,547 words total (the five English header lines and the final Gutenberg footer line are paratext and are dropped; the post-drop count is reported in the results).
  Seeded shuffle (`random.Random(20261216)`) of all words: first **2,000 = test words**
  (encrypted in the control), next **5,000 = model-training words** (estimate the
  language model). The two sets are disjoint. Words of length 0 ignored.
- **ZL**: paragraph lines only (`meta` matching `^[@+=&*]P`), tokens exactly as in the
  jsonl. Symbol stream = the characters of the tokens (EVA digraphs such as `ch` are
  treated as two symbols; this is a stated limitation). Alphabet and mapping are fixed in
  section 6.2.

## 3. Control cipher

Alphabet `A = {0..25}` (a=0, ..., z=25). A word `w` of length `L` is encrypted
letter-wise:

```
c[p] = (w[p] + k[p]) mod 26,   p = 0..L-1
```

The key `k[p]` depends only on the position `p` in the word (the minimal
Alberti/volvelle step: one shift per position, reset at every word).

Pre-registered keys:

- **POS_K1 (primary)**: `k[p] = p mod 26` (the example given in the task).
- **POS_K2 (robustness)**: `k[p] = (5p + 3) mod 26`.
- **NEG_ID (diagnostic)**: `k[p] = 0` (identity cipher).

## 4. Solvers

Language model `q`: Latin letter unigram from the 5,000 training words with add-0.5
smoothing, `q[y] = (n[y] + 0.5) / (N + 13)`.

For a position `p`, let `c[x]` be the ciphertext letter counts over the 2,000 test words
(`N_p = sum_x c[x]`) and `L_p(s) = sum_x c[x] * log q[(x - s) mod 26]` the log-likelihood
of shift `s`.

- **S1 (primary): per-position EM.** Latent variable = shift `s` with weights `w_s`,
  initialised uniform `1/26`. Repeat up to 500 times:
  - E-step: `r_s proportional to w_s * exp(L_p(s))`;
  - M-step: `w_s = r_s / sum r`;
  - stop when `max_s |w_s - w_s_old| < 1e-12`.
  Recovered key `khat[p] = argmax_s w_s`. The final `w` is recorded.
- **S3 (diagnostic only): hard frequency matching.** `khat_ML[p] = argmax_s L_p(s)`.
- **S2 (diagnostic only): position-specific EM.** Same EM but with a position-specific
  model `q_p[y] = (n_p[y] + lambda * q[y]) / (N_p_train + lambda)` estimated from the
  training words at position `p`, `lambda = 20`. This tests whether the key is
  recoverable *when the positional plaintext distribution is known*; it is never used
  to rescue a failing S1.

For every position I record `N_p`, the true shift, `khat`, the rank of the true shift
under `L_p`, and the margin `L_p(best) - L_p(second)`.

## 5. Pre-registered decision rules

- **C1 (control passes).** For POS_K1, S1 recovers the exact shift for **every** position
  `p` with `N_p >= 100`. This is the primary criterion.
- **C2 (descriptive).** Over positions with `30 <= N_p < 100`, S1 is exact on at least
  90%. Reported, not used to declare the control passed.
- POS_K2 is reported with the same rule; NEG_ID is reported as a bias diagnostic.
- **If C1 fails for POS_K1: the control FAILED.** I document why (using S3/S2/NEG_ID
  diagnostics), do **not** run the ZL stage, and stop. No ZL claim is made.

## 6. ZL stage (runs only if C1 passes)

### 6.1 Solver

The same S1, applied to ZL words with the Latin `q`.

### 6.2 Mapping EVA to the Latin alphabet

Count characters over all paragraph tokens. Keep the **top 26** characters by
frequency; tokens containing any other character are dropped (their share is
reported). Sort the 26 kept EVA characters by descending count and map them, rank by
rank, to the 26 Latin letters sorted by descending `q`. This frequency-rank mapping is
fixed now; a second mapping (EVA sorted alphabetically to a-z) is reported only as a
robustness check.

### 6.3 Statistics and interpretation rule

- `G = sum_p max(0, L_p(khat[p]) - L_p(0))` in bits (gain over the identity key).
- **Null**: 200 word-internal letter shuffles of ZL (each word's letters permuted,
  word lengths kept). Same mapping and solver; `p = (1 + #{G_null >= G}) / 201`.
- **Held-out check**: split the ZL words into halves A/B (seeded). Fit `khat` on A,
  measure the per-letter gain on B, `g_B`.
- **Pre-registered ZL verdict "consistent with a position-dependent key"** only if
  `p < 0.05` **and** `g_B > 0.01` bit/letter. Otherwise the ZL verdict is negative or
  inconclusive. Because the Latin model is not a Voynichese language model and the
  EVA-to-Latin map is arbitrary, even a positive would only justify a better-specified
  follow-up, never a decipherment claim.

## 7. What the outcomes mean

- **Control fails**: the naive frequency/EM solver cannot identify position-dependent
  keys even on Latin; the reason (positional plaintext distributions differ from the
  global unigram) is itself the result, and the ZL question is not testable this way.
- **Control passes and ZL is negative**: no evidence for this key family in ZL at the
  tested positions.
- **Control passes and ZL is positive**: only a go/no-go signal for a better model, not
  a reading.

## 8. Reproducibility

Python 3.14, standard library only. Code in `src/`, raw numbers in `data/` (JSON),
report in `REPORT.md`. All outputs stay in this folder.
