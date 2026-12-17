# C2b - Lexicon crib: anchoring a partial key with known Latin words

Workstream C2b, wave 23, Voynich assault, 2026-12-17.
Pre-registration: `PRE-REGISTRATION.md` (sha256 `0f09e559...a600b`), written
before any solver run. Fixed eval configuration: `RUN_CONFIG.txt`
(sha256 `faeddc0b...55d6e`). No word of the Voynich manuscript is assigned a
meaning; the manuscript was never run.

## Résumé (français)

Ce workstream teste si des mots latins connus (« cribs ») peuvent ancrer une
partie de la clé d'un chiffrement homophonique de type Naibbe, puis se
propager grâce à un modèle de langue. La pré-enregistrement autorisait 20 mots
fréquents (condition primaire ; 50 en secondaire) et exigeait 0,60 de précision
par jeton et 0,80 par caractère sur l'ensemble de test. Le solveur (EM avec
segmentation en mots contraints par le lexique) s'effondre sur un texte
répétitif de mots courants : sur le contrôle latin en clair (identité), il
n'atteint que 0,053 par jeton, donc l'outillage échoue même quand la réponse est
connue. Sur Naibbe, le résultat pré-enregistré est 0,0495 par jeton et 0,2734
par caractère : calibration échouée, aucun run sur le manuscrit. Des contrôles
oracles montrent que même en ancrant les mots aux emplacements exacts, la
propagation vers les jetons non ancrés reste au niveau du hasard (0,0 au niveau
jeton ; 0,033 au niveau glyphe avec 77 % des glyphes ancrés). Résultat négatif
documenté : l'approche par cribs lexicaux ne franchit pas la calibration
Naibbe.

## 1. Question

Can a crib/lexicon-constrained solver recover the Latin plaintext of the
Naibbe control, given the ciphertext, a character LM trained on a different
Latin text, and a list of K common Latin words - without knowing where those
words occur? This is calibration C2b, a gate for any Voynich application.

## 2. Pre-registered resources and criteria

- Crib lexicon: the K most frequent word forms of the Cicero LM corpus,
  computed mechanically. **K = 20 primary**, K = 50 secondary, full lexicon
  (4,277 types) as a non-validating diagnostic.
- Success: **token accuracy >= 0.60 AND character accuracy >= 0.80** on the
  held-out eval split (194 lines, 7,017 tokens, 10,650 letters), same
  evaluator as C2.
- Kill rule: no Voynich run unless both criteria pass.
- Budget cap: 8 restarts x 12 EM rounds. Final configuration:
  K = 20, lambda = 0.5, 2 restarts x 5 rounds, alpha = 0.5, length prior 0.5,
  seed 20261216 (`RUN_CONFIG.txt`).

## 3. Method

Token-level key: every ciphertext token is 1-2 plaintext letters (a property
of the Naibbe token structure). The key q(t -> s) maps each token *type* to a
distribution over 702 strings s of length 1-2. The plaintext is modelled as a
sequence of words: a crib-lexicon word (probability 1-lambda) or an unknown
chunk handled by the character LM (lambda). The observed token boundaries
chunk each word into 1-2 letter pieces emitted by q. E-step: Viterbi over
(token position x LM bigram state) with lexicon word transitions; M-step:
expected counts renormalise q with a Dirichlet prior from Latin letter
statistics, with the token-length marginal pinned to the prior. Restarts are
ranked by the 5-gram LM score of the decoded text, exactly like C2.

## 4. Results

### 4.1 Held-out eval (pre-registered run)

| run | token acc | char acc | LM score |
|---|---|---|---|
| **lexicon-crib solver (K=20)** | **0.0495** | **0.2734** | -10,474 |
| control: random mapping | 0.0020 | 0.1954 | - |
| control: marginal-frequency mapping (no LM, no cribs) | **0.0656** | 0.2324 | - |

**Verdict: NOT VALIDATED.** Token accuracy 0.0495 < 0.60 and character
accuracy 0.2734 < 0.80. The solver is *worse* in token accuracy than the
trivial marginal-frequency mapping. Per the pre-registration, it is not
applied to ZL3b-n.txt. No Voynich run was made.

### 4.2 Identity control (known answer)

The same pipeline on unencrypted Gellius chunked into the same 1-2 letter
tokens (true key = identity): token accuracy **0.0527**, character accuracy
0.2726. The machinery cannot recover a known answer. Pre-registered
consequence: no conclusion about Naibbe specifically can be drawn from the
solver's failure - the approach itself is broken. Diagnosis: the decoded text
collapses to repetitions of the most frequent crib words ("etiametiamesse...").
MAP decoding under a character LM prefers such text: the 5-gram LM scores the
degenerate string at -1.41 nats/letter vs -2.45 for real Latin. The same
preference holds with a full-lexicon word-unigram model (-1.10 vs -3.47), so
the failure is not a missing lexicon but the MAP objective itself.

### 4.3 Oracle-location controls (use truth; diagnostics only)

If the K=20 crib words are anchored at their **true** locations:

- Token-level anchors: 3,525 token occurrences inside crib spans; after
  type-sharing, 1,367 token types cover 6,815 of 10,266 positions (66%).
  EM propagation to unanchored tokens: **0.0** token accuracy (3,451 tokens).
  Anchored positions decode correctly by construction (overall 0.664).
- Atom-level anchors (BPE glyphs as in C2): **241 of 315 atoms (77%)** fixed to
  their true majority letter. Propagation to tokens containing an unanchored
  atom: **0.033** token accuracy (838 tokens; C2's unanchored baseline was
  0.035). Overall 0.513 token / 0.628 char.
- Crib coverage with the true key: the 20 crib words cover only **4,143 of
  15,654 plaintext letters (26%)** even when located perfectly.

So even with a perfect anchoring oracle, the LM-driven EM propagates nothing:
the remaining key is not recoverable by this mechanism. This upper bound is
the central negative result: it is not the crib *discovery* that fails first,
it is the *propagation*.

## 5. Why it fails (honest reading)

1. **No parameter sharing at the token level.** 3,144 token types for 10,266
   tokens: anchoring 1,367 types says nothing about the other ~1,800 because
   each type has its own parameters.
2. **Atom-level sharing exists but EM cannot exploit it.** Even with 77% of
   atoms fixed, the remaining atoms stay at chance: the character LM cannot
   choose between homophones.
3. **MAP degeneracy.** The LM objective rewards repetitive common words; the
   decoder finds them, and EM reinforces them. Length-marginal pinning and
   lambda tuning (0.5 vs 0.9) do not change the picture (dev token accuracy
   0.049 vs 0.048).
4. **Cribs are a small fraction of the evidence.** 20 common words cover 26%
   of letters at best; the rest must come from the LM, which is exactly where
   C2, Q64 (best 0.062) and the oracle runs above fail.

## 6. Limitations

- One crib lexicon definition (mechanical top-K of the Cicero corpus) and one
  LM (Cicero, 12k words). A larger lexicon or a stronger LM would not by
  itself fix the oracle-propagation failure (4.3), which is the binding
  result.
- The token-level key deliberately does not model glyph sharing; the atom-level
  oracle covers that case and also fails.
- The identity control is a homophonic-free case; a solver could in principle
  exploit character identity, which ours does not (correctly, since Naibbe
  does not preserve it). Its failure is evidence about this solver, not about
  the Voynich.

## 7. Files and reproduction

```
PRE-REGISTRATION.md   pre-registered resources, criteria, controls
RUN_CONFIG.txt        final configuration + hashes of code and data
src/common.py         CharLM and metrics (copied from C2, credited)
src/lexsolver.py      lexicon-constrained word-segmentation EM
src/run_dev.py        driver (dev/eval, any split)
src/oracle_crib.py    oracle-location control, token level
src/oracle_atoms.py   oracle-location control, atom level (C2 BPE)
src/c2_solver.py      C2 solver copy for the atom oracle (credited)
src/controls.py       random / marginal-frequency controls
data/                 calibration inputs (hashes in data/HASHES.txt)
results/              eval_final.txt, controls_{dev,eval}.json,
                      oracle_crib_dev.txt, oracle_atoms_dev.txt,
                      identity_control.txt
```

```bash
python3 src/run_dev.py --cipher data/eval_cipher.txt --truth data/eval_truth.txt \
  --truth-tokens data/eval_truth_tokens.json --K 20 --restarts 2 --rounds 5 --lam 0.5
python3 src/controls.py --split eval
python3 src/oracle_crib.py --split dev --K 20 --restarts 2 --rounds 5
python3 src/oracle_atoms.py --split dev --K 20 --restarts 2 --rounds 5
python3 src/run_dev.py --cipher data/identity_cipher.txt --K 20 --restarts 1 --rounds 4 --lam 0.5
```
