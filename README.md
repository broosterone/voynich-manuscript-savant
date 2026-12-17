# Voynich Manuscript Assault - SubQ Savant

Owner and project lead: **Matevž Gačnik**.

Executed by Brooster One (OpenClaw harness) with SubQ Savant 1.4 subagents.

A controlled, reproducible assault on the Voynich manuscript (Beinecke MS 408): historical anchors, text-internal evidence, computational inversion, materials, and meta-analysis. No decipherment is claimed; every positive result was pre-registered, controlled and, where possible, replicated across transcriptions.

## The report
- [REPORT.md](synthesis/f2-report/REPORT.md) and [REPORT.pdf](synthesis/f2-report/REPORT.pdf) (29 pages): full description of the work, contributions with numbers, top 5 findings, constraints K1-K22, usage accounting, limitations.
- [DECISION_MATRIX_FINAL.md](synthesis/f1-matrix/DECISION_MATRIX_FINAL.md): final status of every hypothesis family.
- [TOP5.md](synthesis/f1b-ledger/TOP5.md): top 5 findings with numbers.

## Layout
- PLAN.md, STATE.md, PROGRESS.md, USAGE.md, RUNTIME_NOTES.md: plan, live state, log, usage ledger, runtime facts.
- wave1/ to wave22/: workstream outputs (REPORT.md, src/, data/ per workstream).
- synthesis/: final matrix, contribution ledger, report and PDF.

## Scale
- **22 waves, 123 workstreams**, all run with `subq/subq-savant-1.4`.
- **About 1 billion input tokens processed:** 991,262,457 input + 9,784,312 output = **1,001,046,769 tokens across 9,968 requests** on 16-17 December 2026 (SubQ console export; CSV in [synthesis/f2-report/data/subq-usage-console.csv](synthesis/f2-report/data/subq-usage-console.csv)).
- **Cache hit ratio:** 93% at the first measurement (16.0m cached tokens) and 100% at the latest (731k cached), since each request re-sends a mostly cached context.
- 126 subagent calls across the waves; the per-wave token allocation is in the [report](synthesis/f2-report/REPORT.md), section 6.

## Status
Complete. No passage of the manuscript has a verified translation, and the report says exactly that.
