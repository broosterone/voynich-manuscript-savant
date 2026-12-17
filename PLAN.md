# Voynich Assault Plan

Date: 2026-12-16. Owner: Matt. Executor: Brooster One + SubQ Savant subagents.
State of knowledge: no verified translation of any word; three public transcriptions (ZL, IT, GC/v101); full Yale scans on the NAS; 2026 literature converges that statistics alone cannot decide between cipher, meaningless writing and encoded language.

## Principles
- No decipherment claim without controls: every test is first run on material with a known answer (real language, real cipher, known generator).
- Thresholds and kill criteria are written before looking at results.
- Negative results are deliverables, not failures.
- Each workstream runs in its own folder, writes REPORT.md + src/ + data/, and never modifies shared inputs or sends messages.
- All subagents run on subq/subq-savant-1.4.

## Tracks and workstreams

### A. Anchors (history, provenance)
- A1 Documentary chain: Widemann 1599 sale, Rudolf II, Tepenec, Baresch, Marci, Kircher, Beckx. Deliver a sourced timeline and archive leads.
- A2 Kircher correspondence (APUG / Archivum Pontificiae Universitatis Gregorianae): where the Voynich-related letters are, what to request.
- A3 Marginalia philology: month names, f66r German note, f116v line. What place/language do they imply?
- A4 People and libraries: Baresch's profession, Tepenec's inventory, Marci's estate.

### B. Text-internal evidence
- B1 Corpus and ZL/IT disagreement map: where do expert readings diverge?
- B2 Zodiac crib: month names in Latin script vs repeated Voynich labels across the 12 diagrams.
- B3 Label catalog: star labels (f68), nymph labels, repeated labels across sections.
- B4 Label-image predictive test: do labels for the same depicted object agree more than chance?
- B5 Section vocabulary profiles: which words are section-specific?
- B6 Line grammar: position classes within lines and paragraphs, with generators as controls.
- B7 Paragraph structure: star-marked paragraphs, paragraph-initial words.
- B8 Neighbor dependence: compare Voynich MI to languages, ciphers and generators.

### C. Computational inversion
- C1 Naibbe control corpus: reproduce Greshko's verbose cipher on Latin/Italian.
- C2 Solver calibration: unsupervised segmentation + language model, must crack C1 controls before touching the Voynich.
- C3 Voynich solver run, only if C2 passes.
- C4 Discriminative feature battery: language vs cipher vs generator vs Voynich.
- C5 Known-generator replication: Timm/Schinner, Rugg grille, Schwartz procedure.
- C6 Transcription robustness: rerun key tests on ZL, IT and GC.

### D. Materials and making
- D1 Imaging inventory: what multispectral material is public, what needs a Beinecke request.
- D2 Ink/pigment/section anomalies visible in existing scans.
- D3 Page order: reconcile Layfield & Davis 2026 with quire marks and prior measurements.
- D4 Scribe attribution: Davis's five hands vs measurable text features.
- D5 Pen mechanics: calligrapher pilot design (the repo has a draft).

### E. Meta and bounds
- E1 Statistical bounds: what cannot be distinguished with 38k words; power analysis.
- E2 Literature inventory 2024-2026: every paper, claim and status.
- E3 Replication: independently re-run three key repo findings.

### F. Synthesis
- F1 Decision matrix: surviving hypotheses and the evidence that would kill each.
- F2 Final report to Matt.

## Waves
- Wave 1 (foundation): A1, B1, B2, C1, D1, E2.
- Wave 2 (analyses): B3, B4, B5, B6, C2, D3, E1, E3.
- Wave 3 (push): C3, C4, C5, C6, A3, B8, D5.
- Wave 4: F1, F2.

## Kill criteria
- C3 runs only if C2 cracks the Naibbe Latin control.
- Any positive claim needs p below the pre-registered threshold after multiple-comparison correction, and replication in a second transcription where possible.
- Stop a workstream when its deliverable is a documented negative.

## Reporting
PROGRESS.md is updated after every wave. An hourly automation watches it and reports changes to Matt; if nothing changed, it stays silent.

## 48-hour execution (added 2026-12-16 13:10)
- Horizon: 48 hours. An hourly automation advances the workstream queue in STATE.md, one or two workstreams per run, and updates PROGRESS.md and USAGE.md.
- Final deliverables: GitHub repo 'Voynich Manuscript Assault - SubQ Savant' (owner: Matevž Gačnik) containing (a) REPORT.md and REPORT.pdf with the full description of the work and usage accounting (model uses, calls, tokens in, tokens out), and (b) all final files produced during the run.
- The report and repo must not mention the competition. They may describe SubQ Savant 1.4 usage and the OpenClaw harness. Credit: Matevž Gačnik.
- Usage ledger: USAGE.md, one row per wave, filled from Gateway usage records where available.
