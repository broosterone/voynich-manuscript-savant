# Pre-registration - Q64 resource scaling on the Naibbe calibration

Workstream Q64, wave 21, Voynich assault. Written 2026-12-17 before any new
condition was run. No word of the Voynich manuscript is assigned a meaning.

## Question (source)

Codex repo `docs/PISTES.md`, "Autres pistes non épuisées" (line 153):

> Lexiques historiques plus larges, autres langues, modèles adaptés aux
> abréviations et budgets de recherche plus importants, après calibration
> appropriée.

Translation: larger historical lexicons, other languages,
abbreviation-adapted models and bigger search budgets, after proper
calibration.

Our previous work: `wave2/c2-solver` (calibration NEGATIVE: held-out token
accuracy 0.0355, char accuracy 0.2278, against 0.60 / 0.80). Diagnosis there:
segmentation is not the main bottleneck (F1 0.716); the homophonic mapping is
(even true segmentation + EM gives 0.052 token accuracy).

## What this file fixes before running

All conditions reuse the identical held-out evaluation split of c2:
`wave2/c2-solver/data/eval_cipher.txt` (194 lines, 7,017 tokens),
`eval_truth.txt`, `eval_truth_tokens.json`, seed 20261216, BPE merges 300
unless stated. Input sha256:

- eval_cipher.txt `7934ad3281ce27a35f062a2d2d1b39b3b6eb23a10a22fc78a8eeb32806479f02`
- eval_truth.txt `3b3d6cdfe8571460fb47afd38e27f70979821965b2a9370b03701173eab1e07f`
- eval_truth_tokens.json `1a7ec44fbe828bc25f7145d6f3545a0fad50bfd507794e67854700a6b446e31b`
- latin_lm.txt `d03309eef92ae5f0a3e5cf6e5dda2490ff1cc8cf9f59ed9a56996a1cd2131335`

Solver code is used read-only from `wave2/c2-solver/src/solver.py`; all outputs
go to this folder.

## Conditions

| ID | Budget (merges / restarts / rounds) | LM | Purpose |
|---|---|---|---|
| R1 | 300 / 3 / 5 | Cicero (latin_lm.txt) | replication of the published negative |
| R2 | 300 / 8 / 12 | Cicero | bigger search budget (6.4x EM rounds) |
| R3 | 300 / 3 / 5 | ORACLE (trained on eval_truth.txt) | perfect in-domain lexicon, baseline budget |
| R4 | 300 / 8 / 12 | ORACLE | perfect lexicon + big budget |
| R5 | 600 / 3 / 5 | Cicero | larger atom inventory |

R1 must reproduce the published metrics (token 0.0355, char 0.2278); a
mismatch means the pipeline is not deterministic and all comparisons are
reported with that caveat.

The ORACLE LM is trained on the held-out plaintext itself. It is a
diagnostic upper bound on lexicon quality, never a fair decipherment, and is
labelled as such wherever reported.

## Metrics and success criteria (unchanged from c2)

- Primary: token accuracy (exact 1-2 letter plaintext per token).
- Secondary: character accuracy (Levenshtein alignment).
- A condition is POSITIVE only if token accuracy >= 0.60 AND character
  accuracy >= 0.80.
- Descriptive partial signal: char accuracy >= 0.33.

## Pipeline power control (P1)

Before interpreting any negative, verify that the evaluation pipeline can
reach the bar at all. With the same BPE segmentation as R1, build an oracle
atom-to-letter mapping: each token is aligned left-to-right to its true glyph
split (Naibbe tables, as in c2 `diagnose.py`); every character inherits the
letter of its true glyph; each BPE atom votes with the majority letter over
its character span (atoms spanning two letters are still counted by their
majority). Decode with this mapping and compute token / char accuracy.

Pre-registered reading of P1:

- If P1 token accuracy < 0.60, the 0.60 token bar is not attainable under
  this segmentation even with a near-perfect mapping. The c2 negative then
  mostly reflects metric/segmentation headroom, not mapping failure, and the
  calibration must be redesigned before any resource scaling is meaningful.
- If P1 token accuracy >= 0.60, the pipeline has power and a negative R2/R5
  is informative about the solver.

## Decision table (fixed in advance)

- R2 or R5 POSITIVE -> resources (budget or atom inventory) suffice; Q64 stays
  open with a concrete working configuration.
- R2 and R5 negative, R3 and R4 negative -> neither bigger budgets nor a
  perfect lexicon overcome the bottleneck; Q64's listed text-side resources
  cannot close the calibration. What is missing is a mapping algorithm that
  exploits token bigram structure, not more data or compute.
- R2/R5 negative, R3 or R4 POSITIVE -> only an essentially oracle lexicon
  helps; larger historical lexicons would have to be near-perfect models of
  the plaintext language/register to matter.
- P1 < 0.60 -> all solver negatives are read as "calibration underpowered",
  and no statement about resources is made.

## On "other languages" and "abbreviations"

- Other languages: the oracle LM is a best-possible model of the actual
  plaintext; no other language's LM can have higher expected likelihood on
  the true plaintext. EM is non-convex, so another LM could in principle
  escape a local optimum by accident; this is treated as model-quality upper
  bound, not a strict bound on search dynamics.
- Abbreviations: the Naibbe control has no abbreviation mechanism, so
  abbreviation-adapted models have no calibration corpus here. This clause
  is recorded as not testable with the current controls (it belongs to Q63's
  joint segmentation).
