# P position-key retry - REPORT

**Workstream P (position-key solver), retry, wave 12** - Voynich assault, 2026-12-16.
Folder: `wave12/p-position-key-retry/`. Pre-registration: `PRE-REGISTRATION.md` (written before
any solver statistic). Code: `src/poskey.py`. Raw numbers: `data/control_results.json`,
`data/zl_results.json`, `data/zl_results_alpha.json`.

## Résumé (français)

**Question.** Une clé de chiffrement dépendant de la position dans le mot est-elle récupérable
par fréquence/EM à partir du seul texte chiffré ? **Source.** PR #8 de
alxbouchard/voynich-research (famille « Alberti à 4 registres + Volvelle à 17 phases » de
exp15) et la pré-inscription sans résultat de wave11/p-position-key-solver. **Données.**
20 508 mots latins (César, Gutenberg #218), dont 2 000 mots chiffrés et 5 000 mots pour le
modèle de langue ; ZL (34 927 jetons retenus). **Méthode.** Chiffre de César par position,
solveur EM par position avec unigramme latin, seuils pré-inscrits C1/C2, puis ZL seulement si
le contrôle passe. **Résultats.** Contrôle réussi : 11/11 positions (N>=100) récupérées
exactement pour la clé p mod 26, 11/11 aussi pour (5p+3) mod 26 et pour l'identité ; marge
minimale 195,7 bits. Sur ZL avec l'appariement fréquence-rang : G = 34,87 bits contre une
médiane nulle de 58,58 (p = 0,851), gain hors-échantillon 1,18e-4 bit/lettre : négatif.
**Limites.** Modèle latin (pas voyniche), appariement EVA-Latin arbitraire, structure
positionnelle du Voynich très forte. **Prochain test.** Modèle bigramme avec validation
croisée et invariance à l'appariement.

## 1. Question and source

**Question.** Can a per-position Caesar key - the shift depends on the letter's position in
the word - be recovered from ciphertext alone by frequency/EM? If and only if a known-answer
control passes, apply the same solver to ZL and report.

**Source.** PR #8 of `alxbouchard/voynich-research` (entry in `docs/VEILLE_2026-12.md` on
`JF10R/voynich`). Its `exp15` transducer combines "Alberti à 4 registres + Volvelle à 17
phases", i.e. a substitution whose key changes with position, and the PR reports zero
validated candidate on ZL/IT above its null witness. A prior attempt in this project,
`wave11/p-position-key-solver/`, left a pre-registration for a statistical detector but no
report and no results. This retry is deliberately narrow and known-answer-first: prove the
solver on a synthetic control before touching ZL.

## 2. Data

| corpus | source | use |
|---|---|---|
| LATIN | `wave2/e1-bounds/data/latin_pg218.txt` (Caesar, Gutenberg #218) | control plaintext and language model |
| ZL | `wave1/b1-corpus/data/tokens_zl.jsonl` (from ZL3b-n) | conditional stage |

- LATIN: lowercase, words = maximal runs of a-z; the five English header lines and the
  Gutenberg footer are dropped as paratext. 20 508 words remain. A seeded shuffle
  (seed 20261216) gives **2 000 test words** (enciphered) and **5 000 disjoint training
  words** (language model).
- ZL: paragraph lines only (meta matching ^[@+=&*]P), tokens as in the jsonl; EVA digraphs
  such as ch are treated as two symbols (stated limitation). 35 075 tokens, 34 927 kept
  after alphabet restriction (0.42% dropped), 174 464 letters.

## 3. Method

### 3.1 Control cipher

Letters are 0-25. For a word w, `c[p] = (w[p] + k[p]) mod 26` at each position p: one
Caesar shift per position, reset at every word (the minimal Alberti/volvelle step).

Pre-registered keys: **POS_K1** `k[p] = p mod 26` (primary), **POS_K2** `k[p] = (5p+3) mod 26`
(robustness), **NEG_ID** `k[p] = 0` (identity, diagnostic).

### 3.2 Solver

Language model q: add-0.5 smoothed Latin letter unigram from the 5 000 training words.
For position p, with ciphertext counts c[x] and `L_p(s) = sum_x c[x] log q[(x-s) mod 26]`:

- **S1 (primary): per-position EM** over a 26-component shift mixture, uniform
  initialisation, up to 500 iterations, tolerance 1e-12; recovered key = argmax weight.
- **S3 (diagnostic): hard frequency matching**, argmax L_p(s).
- **S2 (diagnostic): the same EM with a position-specific model** q_p estimated from the
  training words at position p, backed off to q with lambda = 20. It tests whether the key
  is recoverable when the positional plaintext distribution is known; it is never used to
  rescue S1.

Per position I record N_p, the true shift, the recovered shift, the rank of the true shift
under L_p and the best-vs-second margin.

### 3.3 Pre-registered rules

- **C1:** for POS_K1, S1 is exact at **every** position with N_p >= 100 (primary criterion).
- **C2:** at least 90% exact over positions with 30 <= N_p < 100 (descriptive).
- If C1 fails, the control fails and the ZL stage is not run.

### 3.4 ZL stage

Same S1 on ZL with the Latin q. The 26 most frequent EVA characters are mapped rank by rank
(by frequency) to the 26 Latin letters (by q); tokens with other characters are dropped.
Statistics: gain over identity, `G = sum_p max(0, L_p(khat[p]) - L_p(0))` in bits; a null of
200 word-internal letter shuffles; and a held-out check (key fitted on half the words,
per-letter gain measured on the other half). Pre-registered verdict "consistent with a
position-dependent key" requires p < 0.05 **and** held-out gain > 0.01 bit/letter. A second,
arbitrary alphabetical mapping is reported as a robustness check only.

## 4. Results

### 4.1 Synthetic control (2 000 Latin words)

| key | positions N>=100 | S1 exact | positions 30-99 | S1 exact | min margin (bits) |
|---|---|---|---|---|---|
| POS_K1 | 11 | **11/11** | 2 | 2/2 | 195.7 |
| POS_K2 | 11 | **11/11** | 2 | 2/2 | 195.7 |
| NEG_ID | 11 | 11/11 | 2 | 2/2 | 195.7 |

The median margin at N>=100 is 2 096 bits; the true shift is rank 0 at every position with
N>=100 (rank 1 only at N = 6 and 2). N_p = 2000, 1981, 1725, 1504, 1317, 1094, 843, 595,
427, 265, 152 for p = 0..10. S2 (position-specific model) is also exact 11/11.

**The control PASSES (C1 and C2).** The three controls have identical margins, as expected
by shift equivariance of the solver.

Implementation note: the first execution had an indexing bug that made q uniform (all
margins zero). It was fixed before the recorded run; no design element or threshold changed.

### 4.2 ZL (conditional stage, run because C1 passed)

| mapping | G (bits) | null median | null p95 | p | held-out (bit/letter) | pre-registered verdict |
|---|---|---|---|---|---|---|
| freq-rank (primary) | 34.87 | 58.58 | 98.75 | 0.851 | 1.18e-4 | **negative** |
| alphabetical (robustness) | 625 746.4 | 522 248.3 | 523 601.0 | 0.0050 | 3.685 | numerically positive, not evidentiary |

With the primary mapping the observed gain is *below* the median of the shuffled null: the
solver gains more on structureless text than on ZL. The recovered key is the identity at 12
of 16 positions (non-zero only at p = 11, 12, 13, 15, where N_p is small). The held-out gain
is 1.18e-4 bit/letter, two orders of magnitude below the 0.01 threshold. **ZL verdict:
negative.**

The alphabetical mapping is deliberately arbitrary, and it flips the outcome: every position
gets a non-zero shift and both numerical criteria are met. This is the expected signature of
Voynichese's strong positional structure being absorbed by 16 free shift parameters under a
mismatched alphabet, not of a key: the two mappings disagree, so the statistic is not
mapping-invariant and cannot identify a key. The pre-registered primary mapping governs, and
the robustness check fails.

## 5. Limitations

- The language model is Latin, not Voynichese; there is no validated positional plaintext
  model for the Voynich text, and the EVA-to-Latin mapping is arbitrary by necessity.
- Per-position shifts are not identifiable without such a model: any positional distribution
  can be explained by a per-position relabelling. The two ZL mappings demonstrate this
  directly.
- Only 2 000 words were enciphered; positions beyond p = 10 have few observations.
- The tested family is a Caesar shift per position, not a general substitution per position;
  the key resets at every word, not at every line.
- EVA digraphs are treated as separate symbols.
- The control's success establishes a solver capacity in this constructed family, not a
  general decipherment ability.

## 6. Next test

Use a character bigram (or trigram) language model instead of a unigram, with held-out
cross-validation, and require the result to be invariant to the alphabet mapping. A real
position-dependent key should improve an independently trained language model on held-out
text; a mere position effect should not survive that test. Repeating the control on IT2a as
an independent transcription would check that any ZL effect is not transcription-specific.

## 7. Files

`PRE-REGISTRATION.md`, `src/poskey.py`, `data/control_results.json`,
`data/zl_results.json`, `data/zl_results_alpha.json`, `data/zl_run.log`,
`data/zl_run_alpha.log`. Python 3.14, standard library only; inputs are read-only and
identified by SHA-256 in the JSON outputs.
