# Q53 - PRE-REGISTRATION

**Workstream Q53 (message-or-generator test in Italian and other languages), wave 20, Voynich assault, 2026-12-17.**
Folder: `wave20/q53/`. Written and saved **before any statistic of this workstream was computed**
(only source files were read and file formats/availability inspected).

## Open question (verbatim from the map)

Q53 - "Message-or-generator test: redo it in Italian and other languages with a letter model
built on several authors, after checking power on the matched control."
Source: `docs/PISTES.md`, section "Pistes des 8 et 9 décembre" (Codex repo
`alxbouchard/voynich-research`). Partial work listed in `wave9/q1-open-questions/OPEN_QUESTIONS_MAP.md`:
`wave3/c4-battery` (C4 includes Italian prose among controls; no multi-author model).

The underlying Codex study is `research/2026-12-08-message-ou-generateur/` (report, protocol,
code and JSON files fetched into `data/`).

## What is already established by the Codex repo (documentary input, not our result)

1. The solver reads Naibbe ciphertexts of Latin/Dante at 95-96 % exact words when the symbol
   inventory is not diluted (calibration).
2. On the Voynich B pages, the **matched control** (a known text enciphered with the exact
   symbol inventory and frequencies of the Voynich section) is read with a **Latin** letter
   model (93.1 % exact words among words read), so the chain can work on B in Latin.
3. With an **Italian** letter model built on Dante alone the B matched control is **not** read
   (27.8 % exact words among words read; order gain 0.74).
4. The requested follow-up - a **multi-author Italian model** - was already run (9.5 M letters,
   6 authors, `SOURCES_ITALIEN.json`): B matched control still **not read** (26.5 %, gain 0.75);
   A: 14.5 %. The Voynich was therefore not run with that model (no power).
5. Shortened Naibbe controls (`PUISSANCE.json`, true messages of the tested family) are read at
   0.15-1.13 % exact words at 16-17 letters/symbol, 0.4-0.9 % at 21 letters/symbol, 8.9-15.1 %
   at 30-32, and 18.3 % at 44.

## Question of this workstream

Can the multi-author-model route give the message-or-generator test **power in Italian**?
If not, what exactly is missing, and what can be established instead from the available text?

## Data

Read-only inputs:

| id | description | location |
|---|---|---|
| ZL | Voynich, EVA- transcription ZL3b | `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt` |
| IT | Voynich, EVA-T transcription IT2a | `/home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt` |
| LAT | Caesar, *De Bello Gallico* I-IV, PG #218 | `wave2/e1-bounds/data/latin_pg218.txt` |
| ITA | Manzoni, *I promessi sposi*, PG #45334 | `wave3/c4-battery/data/pg45334_raw.txt` |
| CODE | Codex study code + JSON (RAPPORT, PROTOCOLE, commun.py, essai.py, executer.py, modele_langue.py, temoin_apparie.py, puissance.py, solveur.cpp, PUISSANCE.json, TEMOIN_APPARIE.json, TEMOIN_APPARIE_ITALIEN2.json, SOURCES_ITALIEN.json) | fetched into `data/` |

Only paragraph-type (P) IVTFF lines are used for ZL/IT, with the Codex parser `commun.lire_ivtff`.

## Experiments

### R1 - Documentary synthesis (no computation)

Compare the Q53 request with the Codex follow-up already published; report what is answered,
what is not, and with which numbers. No threshold.

### R2 - Independent replication of the matched-control design in ZL B (computed)

**Purpose.** The published failure of the Italian matched control can come from (a) the letter
model, (b) the plaintext (Dante), or (c) the solver's search. R2 separates them with a
symmetric 2x2 design on the B section of ZL.

**Fixed settings (identical for all cells).**

- Section: Voynich ZL B pages, blocks of 10 lines, 4 blocks train / 1 block test (every 5th
  block is test), exactly as `executer.py`.
- Language models: order-5, 22 letters, absolute discounting 0.75, no end-of-line symbol
  (`modele_langue.py` unchanged). Each model is built from the **first 85 %** (by raw
  characters) of its text, normalised. Plaintext for a matched control: the first 120,000
  normalised letters of the **last 15 %** of that text (held out from its own model).
- Matched control: `fabriquer` from `temoin_apparie.py`, unchanged, seed 20261208, with
  `uni` taken from the language model **used to decode** that cell (as in the published
  code).
- Solver: `solveur.cpp` compiled unchanged; lambda 2, 1000 sweeps, T0 400, T1 5, 6 seeds
  (1-6), symbol threshold `seuil=20` (the published matched-control setting).
- Cells: plaintext P in {LAT, ITA} x language model L in {LAT, ITA} = 4 real runs; each
  also run once on words shuffled inside each block (seed 1) for the order gain = 8 runs.

**Metrics (per run).** test_bits (bits/letter on the held-out block, solver definition),
train_bits, exact words among words read (a word is "read" when no letter is masked),
order gain = shuffled test_bits - real test_bits.

**Power criterion (fixed in advance, taken from the Codex calibration).**
A cell has **demonstrated power** iff exact words among read >= 80 %.

**Attribution rules (fixed in advance).**

- If the sanity cell (P=LAT, L=LAT) is not read, the pipeline is declared invalid and no
  cross-cell conclusion is drawn.
- For a given plaintext, it is "model-limited" if it is read with its own model but not with
  the other one, "plaintext-limited" if it is read with neither or both, "model-specific" if
  it is read only with the foreign model.
- Oracle check per cell: score the true plaintext under the cell's LM with the solver's
  windowing (5-letter windows inside words). Also score 20 random keys drawn from the LM
  unigram (solver initialisation). Classification, fixed thresholds:
  - **search failure** if oracle bits <= 3.0 and solver test_bits >= 5.0;
  - **model/plaintext mismatch** if oracle bits >= 4.5;
  - otherwise **intermediate**.
  Rationale: 3.0 bits/letter is roughly the level at which Naibbe controls are read; 4.5 is
  the noise level reported by the Codex study.

**Interpretation rule for Q53 (fixed in advance).** If no Italian-plaintext cell reaches
80 %, while the Latin sanity cell does, the conclusion is that enlarging the Italian model
cannot by itself give the test power, and the observed limit is attributed by the oracle
classification. If an Italian cell reaches 80 %, the multi-author route remains viable and
Q53 would be closable by a model, not by a solver change.

**Honest limits, known before the run.** R2 uses our own Italian plaintext (Manzoni, prose,
19th c.) and Latin plaintext (Caesar) instead of Codex's Dante and Columella, and single-author
models instead of the 6-author model: it is an independent design replication, not a byte
reproduction of the published numbers. The published values are quoted separately, never
merged with ours. ZL B is the section where the Latin chain works; results do not extend to A
or IT without a new run.

### R3 - Power curve from the published data (no new computation)

Tabulate PUISSANCE.json: letters/symbol vs exact words; state the interpolation-free reading
(only the computed points).

## Reporting rules

- Every run is reported, including negatives; no threshold is changed after the results.
- All our numbers are marked as ours; Codex numbers are quoted with their source.
- No word is assigned a meaning; the matched control is a known plaintext, not a translation
  of the Voynich.
- French abstract only in REPORT.md; everything else in English.

## Files planned

`PRE-REGISTRATION.md`, `REPORT.md`; `src/` (our scripts: `oracle.py`, `run_cells.py`, driven by
`commun.py`/`modele_langue.py`/`solveur.cpp` copies from the Codex repo kept in `data/codex/`);
`data/` (inputs, our JSON results).
## Addendum A (2026-12-17, before any statistic was computed)

Feasibility check of the input sizes (no result computed yet): with the 85 %/15 % split,
the Latin text leaves only 18,503 normalised letters of plaintext, while the B matched
control consumes about 27.6 k letters (22.1 k training + test). `fabriquer` would exhaust
the plaintext iterator.

**Fix, applied identically to both languages:** the language model is built from the
**first 70 %** of the raw text, and the matched-control plaintext is the first 120,000
normalised letters of the **last 30 %**. The model and the plaintext stay disjoint and
held out; no other setting changes. Nothing else in this pre-registration is modified.
