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
- **23 waves, 127 workstreams**, all run with `subq/subq-savant-1.4`.
- **About 1 billion input tokens processed:** 1,073,583,179 input + 10,328,114 output = **1,083,911,293 tokens across 10,589 requests** on 16-17 December 2026 (SubQ console export; CSV in [synthesis/f2-report/data/subq-usage-console.csv](synthesis/f2-report/data/subq-usage-console.csv)).
- **Cache hit ratio:** 93% at the first measurement (16.0m cached tokens) and 100% at the latest (731k cached), since each request re-sends a mostly cached context.
- 130 subagent calls across the waves; the per-wave token allocation is in the [report](synthesis/f2-report/REPORT.md), section 6.

## Top 5 results

1. **Within-line word dependency: 0.180 bits** in ZL (IT 0.166), 5.7x Latin (0.032) and far above every cipher or generator tested (Naibbe 0.004, Timm 0.005). Survives position, length, line-filling, hand and transcription audits. The strongest anomaly of the project.
2. **Line-final register: V = 0.1127** vs 0.0224 under the shuffle null. Line ends carry a distinct, shorter word profile (`daiin`, `dy`, `am`, `dal`), and it is a line-end rather than paragraph-end effect.
3. **Stable repeated-sign identity: +0.396 (ZL), +0.401 (IT), +0.267 (GC)** over the frequency baseline and above n-gram controls. Necessary for stable sign values, not proof of them.
4. **The S127 anagram hypothesis is refuted:** for any within-word rearrangement with 1-2 spellings per letter, the bag channel cannot preserve the plaintext dependence that Hebrew shows (G 0.038 vs 0.85).
5. **Section vocabularies are real:** 183 of 188 ZL-significant section words replicate in IT (Spearman 0.88-0.99).

None of these is a translation. Details in [TOP5.md](synthesis/f1b-ledger/TOP5.md) and the [report](synthesis/f2-report/REPORT.md).

## Status
Complete. No passage of the manuscript has a verified translation, and the report says exactly that.
