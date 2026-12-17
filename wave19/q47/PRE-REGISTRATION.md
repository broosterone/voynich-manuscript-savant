# PRE-REGISTRATION - Q47: restart conditions after the S89 stop

Workstream Q47, wave 19, project *Voynich assault*, 2026-12-17.
Folder: `wave19/q47/`. Deliverable: `REPORT.md`.

## 1. The question, in the repo's own words

`docs/PISTES.md` (section *Arret precedent apres l'etude 89*, after the study-89 report):
"Il faudrait une correspondance independante et attestee, une observation materielle
predite differemment par les deux lectures, ou un lecteur qui reussisse a l'aveugle sur de
veritables abreviations." ("A restart would need an independent and attested correspondence,
a material observation predicted differently by the two readings, or a reader succeeding
blindly on real abbreviations.") The same section adds: "Un changement de seuil apres coup
ne justifierait pas une reprise" (a post-hoc threshold change would not justify a restart).

Three conditions are therefore named. Call them **C1** (independent attested
correspondence), **C2** (material observation with different predictions), **C3** (blind
reader on real abbreviations).

## 2. Material read before this registration

Codex repo (`alxbouchard/voynich-research`, main): `docs/PISTES.md`;
`research/2026-12-14-gestes-du-scribe/RAPPORT.md`, `LECTEUR.md`, `DECISION.md`,
`history89.py`, `resultats/20-ordre/scores.csv`, `resultats/21-historique/decisions.csv`,
`resultats/22-arbitrage/scores.csv`, `resultats/23-limites/roundtrip.csv`;
`research/2026-12-13-coupures-obligatoires/BILAN_FINAL.md`, `EXEMPLES.md`.

Our project: `wave7/e4-decisive/REPORT.md`, `wave2/c2-solver/REPORT.md`,
`wave6/x1-refill-visibility/REPORT.md`, `wave6/x3-pause/REPORT.md`,
`wave5/d5-pen-pilot/REPORT.md`, `wave15/q07-contemporary-witness/REPORT.md`,
`wave1/a1-anchors/REPORT.md`, `wave4/a4-people/REPORT.md`.

The repo's published numbers are the **object** of the audit, not its output. No derived
computation of this workstream has been run at the time of writing. The rules below are
fixed before the audit is executed.

## 3. Operational criteria (fixed now)

### C1 - independent attested correspondence

A candidate is a **C1 witness** iff:

- **(a) external:** it originates outside MS 408 and outside any reasoning that uses the
  manuscript; its content is fixed without seeing the Voynich text;
- **(b) attested:** its text or provenance is documented by a primary record or by
  scholarship that examined the primary record (not conjecture, not a modern summary);
- **(c) predictive:** it yields at least one specific, checkable prediction about MS 408
  (a sign value, a mapping, a parallel passage) that was not chosen using the manuscript.

**C1 = MET iff at least one C1 witness exists in the record; otherwise NOT MET.**
A document that is attested but makes no proposition about the text is not a witness.

### C2 - material observation predicted differently by the two readings

For a pair of readings (R1, R2) of one locus and an observation O, it is a **C2 witness** iff:

- **(a) necessary difference:** R1 and R2 *necessarily* predict different outcomes for O
  (not merely permit different ones - the study-89 DECISION.md states the same rule);
- **(b) material:** O is a material property - stroke order, pen lift, ink layering,
  deposition or geometry - measurable on the object or its images;
- **(c) obtainable:** O is obtainable by a stated method (flat scan, raking light,
  microscopy, physical examination of the object).

**C2 = MET iff at least one C2 witness exists; otherwise NOT MET.**
A difference that is confined to how the same written string is grouped into units, with
no commitment about how the pen moved, is not a difference in material predictions.

### C3 - blind reader succeeding on real abbreviations

The repo's own pre-registered rule (`LECTEUR.md`, implemented in `history89.py`) is
recomputed per sign from `resultats/22-arbitrage/scores.csv` and `21-historique/decisions.csv`:

- `total = tokens_query`, `n = scored`, `direct`, `reverse`, `unaligned`;
- reference reading `ref = a` if `4*direct >= 3*n`, else `a[::-1]` if `4*reverse >= 3*n`,
  else `?' (a = the conventional expansion, e.g. us for the sign ꝰ);
- `sufficient = (n >= 12) and (2*n >= total) and (ref != ?)`;
- `success = sufficient and (ref == proposal)`.

The report's stated bar is **"at least three historical successes including `&`"**.
**C3 = MET iff a blind reader reaches >= 3 successes including `&`, with every threshold
unchanged.** Partial blindness is recorded as a caveat: `LECTEUR.md` itself states that the
designer knows the expansions being proposed.

## 4. Computed quantities and thresholds

1. **C1 count**: number of C1 witnesses among the external-document candidates inventoried
   by Q07 (23 elements), A1 (8 hand-offs, 3 sought inventories), A4 and the Codex BILAN.
   MET iff count >= 1.
2. **C2**:
   - `T` = number of loci where the two 19-unit tables decompose the same EVA string
     differently (`roundtrip.csv` rows with `distinct = 1`);
   - `M` = number of those T differences that are material under 3(b): a difference is
     material only if it changes the required stroke sequence or pen-lift sequence;
   - `O` = obtainability of a discriminating observation, recorded separately (flat scan
     vs physical/layering-sensitive method);
   - C2 MET iff `M >= 1` (with O recorded). If `M = 0`, C2 is NOT MET whatever O is.
3. **C3**:
   - observed successes `S_obs`;
   - perfect-reader control `S_perfect` = number of signs with `sufficient = TRUE` (an upper
     bound for any reader on this alignment);
   - distance for each sign: additional direct aligned cases needed to make the sign
     sufficient and >= 75% direct, computed as `max(0, ceil(total/2) - n)` for the
     half-alignment rule and `max(0, ceil(0.75*n) - direct)` for the 75% rule (with n
     updated after the alignment gain);
   - C3 MET iff `S_obs >= 3` and `&` is among the successes.

## 5. Controls

- **PC-C1** (procedure positive control): a synthetic candidate with documented external
  provenance and a specific prediction must classify MET; the Marci letter (attested
  document, no proposition about the text) must classify NOT MET.
- **PC-C2**: a synthetic pair where R1 requires a pen lift between `t` and `h` and R2 does
  not, at a crossing whose bar is interrupted, must classify MET - the study-89 Omniglot
  control detected an interruption in 78/78 cases. The actual `octhey` pair must classify
  NOT MET if neither table prescribes pen placement.
- **PC-C3**: the perfect reader on the published alignment. If `S_perfect < 3`, the corpus
  (alignment coverage), not the reader, bounds C3, and that is reported.
- **Negative control C3-N**: our C2 solver on the Naibbe known-answer cipher (char accuracy
  0.228, token accuracy 0.035 against pre-registered 0.60/0.80) shows a blind reader can fail
  even when a correspondence is guaranteed to exist. Recorded as context, never as a C3
  witness.

## 6. What would change each verdict

- **C1**: a documented external source fixing a Voynich mapping without using the manuscript.
- **C2**: a reading pair committing to different stroke orders at an imageable locus, plus
  an imaging modality that resolves ink layering.
- **C3**: a reader reaching >= 3 signs including `&` under the unchanged rule, or new
  alignment methods that raise >= 3 signs to sufficiency.

## 7. Reporting rule

All numbers in `REPORT.md` come from the audit output (`data/audit_results.json`), which
is produced by `src/audit.js` from the fetched files in `data/`. Negatives are reported as
results. If a condition is UNDECIDABLE rather than NOT MET, the missing evidence must be
named exactly.

Written 2026-12-17 before running the audit.
