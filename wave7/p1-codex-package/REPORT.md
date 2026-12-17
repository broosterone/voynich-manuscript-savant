# P1 - Codex package for the parallel Voynich project

**Packaging workstream, 2026-12-16.** Question: can the three Wave 6 extensions (X1 refill visibility, X2 ink bound, X3 pause versus refill) be delivered as a clean, self-contained contribution to `alxbouchard/voynich-research` that follows its conventions without claiming its author's work?

**Verdict:** yes. The package is in this folder: French master document, one-page French summary, mapping table to the host project's open questions, dated pre-registration index, and cleaned, re-runnable code with the exact result tables.

## Data

- Wave 6 outputs: `wave6/x1-refill-visibility/`, `wave6/x2-ink-bound/`, `wave6/x3-pause/` (REPORT.md, PRE-REGISTRATION.md, src/, data/).
- Host repository documents, fetched read-only from `raw.githubusercontent.com` at main, commit `816e49d80f5451d258511b551060feb070ea9d41`: `CONTRIBUTING.md`, `README.md`, `AGENTS.md`, `docs/PISTES.md`, `docs/REPRISE.md`, `NOTICE.md`, and the plume-physics folder (`README.md`, `QUESTIONS.md`, `BORNE.md`, `SUITE.md`, `METHODS.md`, `suite/README.md`).
- No Voynich corpus file, image or transcription was used in this packaging workstream; no page was scored.

## Method

1. Read the host conventions: a study folder should give a French question and verdict, a technical method readable in English, the source list, the dated protocol, code, commands and the minimal outputs for independent control; code transfers and AI tools must be declared; reading, recounting, running original code and independent reproduction must be kept distinct.
2. Restructure the three modules into one package with a single code tree (`src/x1..x3`) and data tree (`data/x1..x3`), keeping each module's original English report as a technical annex and each pre-registration copied unchanged under `prereg/`.
3. Clean the code minimally: package-relative output paths, removal of one non-deterministic timestamp from `data/x1/results.json`, removal of unused imports, attribution comments. No equation, constant, threshold or algorithm was changed.
4. Re-run every script and compare each regenerated table with the Wave 6 original.
5. Write the French master document (`CONTRIBUTION.md`), the one-page summary (`RESUME.md`), the open-question mapping (`TABLE-PISTES.md`), the pre-registration index (`PRE-REGISTRATION.md`) and the English methods annex (`METHODS.md`).

## Results

- **Reproduction after cleaning:** all 18 X1/X2/X3 output files regenerated (X1: `cases.csv` and `profiles.csv` byte-identical; X2: both JSON identical; X3: all 13 files identical, 10 from `run_all.py` and 3 exploratory), with one documented exception: `data/x1/results.json` differs only by the removed timestamp (all other fields identical under `jq`). X1: 12/12 predictions pass; X2: 7 500 dynamic-program pairs and 2 460 window cases, 0 mismatches; X3: the port check passes all 12 published values at `2e-9`.
- **Mapping table:** 20 rows linking host open questions to results; 12 marked answered, 7 extended/partial, 1 explicitly not replayed (the 36.28/55.64 mm third-stroke distances of `suite/README.md`).
- **Package contents:** 6 top-level documents (`REPORT.md`, `CONTRIBUTION.md`, `RESUME.md`, `TABLE-PISTES.md`, `PRE-REGISTRATION.md`, `METHODS.md`), 3 module annex folders, 13 code files, 18 data files and 3 pre-registration copies.
- **Attribution:** the host owns the model, constants, published examples and question documents; the extension protocols, computations, code, controls and verdicts are credited to Matevž Gačnik with Brooster One (OpenClaw, SubQ Savant 1.4), 2026-12-16. The host's `bounds.js` was executed unchanged for comparison but is not redistributed in this package.

## Limitations

- The three original reports are kept in English as technical annexes; the French question/verdict lives in `CONTRIBUTION.md` and `RESUME.md`, which matches the host's "French verdict, English method" convention but is not a full translation.
- The host has no global license declared. The package redistributes none of its files (no reference copies, no images); the contribution is offered for integration under the host project's terms.
- The extensions are model-level computations. Nothing here measures a real quill or ink, and no Voynich count follows.
- The one-page summary compresses numbers; the full values are in the module reports and data files.

## Next test

Submit the package upstream for review (open an issue or PR when the host accepts it), and, on the physical side, run the bench test that all three modules point to: a real quill with mass-based deposit measurement, fixed contact speeds, paired rest versus dip events, and an evaporation witness.
