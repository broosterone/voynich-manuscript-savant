# REPORT.md - Q2 GitHub issues triage: alxbouchard/voynich-research

Workstream Q2, wave 9, *Voynich assault*, 2026-12-16. Read-only fetch via the public
GitHub REST API; snapshots in `data/`; full per-item detail in `ISSUES_MAP.md`.

## Question

Triage the open GitHub issues of alxbouchard/voynich-research (and open PRs): what is
asked, what is the status, and does our project (wave 1 to wave 8) address it?

## Data and method

- `GET /repos/alxbouchard/voynich-research/issues?state=open` and `state=all` (per_page=100),
  `/pulls/{1..9}`, `/issues/{1..8}/comments`, `/pulls/{1..8}/reviews`,
  `/git/trees/main?recursive=1`, plus raw `README.md`, `docs/PISTES.md`, `docs/BILAN.md`,
  `docs/VEILLE_2026-12.md`, `docs/PHASES.md`.
- All requests made on 2026-12-16 (Europe/Ljubljana), unauthenticated.

## Answer in brief

1. **There are no issues at all** - 0 open, 0 closed, ever. All 9 GitHub items are pull
   requests (8 open, 1 merged).
2. **The 5 open internal PRs (#1-#5) are draft, stacked phase reports** with no Voynich
   application (solver/segmentation calibration on Latin/Italian controls); our closest
   work is wave2/c2-solver, which was also negative, plus wave1/c1-naibbe and wave2/e1-bounds.
3. **The 3 external PRs (#6-#8) propose literature links and independent statistical
   audits.** #7 overlaps heavily with our waves 2, 5, 7 and 8; #8 overlaps with waves
   2, 3, 5, 7 and 8; #6 is literature only (wave1/e2-lit).
4. **Named gaps in our coverage:** Montemurro-Zanette I_MZ (PR #7), held-out HMM
   sequential gain (PR #7), anti-apophenia nulls over historical corpora, the
   super-unicity transducer and the MDL/17-signature automaton bench (PR #8),
   position-dependent solver keys (PR #1).
5. **PR #9 was merged** (docs links, +2 lines); nothing remains there.

## Counts

- issues: 0 (open or closed); PRs: 9 total = 8 open (#1-#8) + 1 merged (#9).
- open PRs by origin: 5 draft/internal (#1-#5), 3 external (#6-#8).
- discussion: only #8 (1 comment, 1 bot review, 4 inline review comments).
- repo size at main: 13,111 tree entries.

## Ranked list of what remains

### A. For our project's coverage (ranked by value x feasibility with our data)

| Rank | Item (source) | Why it remains | Effort | Proposed wave-9+ response |
|---|---|---|---|---|
| 1 | Montemurro-Zanette I_MZ test (PR #7) | Not tested anywhere in waves 1-8; PR #7 claims Voynich B 3.3-3.8x fabriquer4 and Naibbe collapse. Cheap with ZL/IT and our existing generators. | Low | Recompute I_MZ on ZL/IT, Latin, Naibbe and Timm-style controls, folio-order independent. |
| 2 | Held-out HMM sequential gain (PR #7) | Our dependence results are plug-in MI, not out-of-sample HMM likelihood; PR #7 reports 8-10x fabriquer4 for Voynich B. | Low-medium | Alternating folio split, HMM vs unigram held-out gain, same controls. |
| 3 | Anti-apophenia null suite (PR #8, exp08b/exp11) | E1's nulls are Latin prose, Naibbe and Timm/Schinner only - not a 40-treatise / 25-language historical screen. | Medium (needs corpora) | Acquire comparable historical treatises, Markov-on-skeleton screen against our anomaly profile. |
| 4 | 17-signature bench + MDL automaton + G9 (PR #8, exp16/17) | Our C4 battery is 10 features and undecided; a comparable signature set would let us position the manuscript against G8b/G9. | Medium-high | Read JF10R code, reuse the 17 signatures on our corpora. |
| 5 | Super-unicity transducer (PR #8, exp15) | We tested cipher families (C7) but not this transducer; the PR itself reports 0 validated candidates. | High | Low priority unless its code is reusable. |
| 6 | Position-dependent key solver (PR #1) | C2 only tested a Naibbe solver; initial/final key tables are untested. | Medium | Replicate on the Naibbe control before any Voynich run. |
| 7 | No-space bijective substitution calibration (PR #3) | Same calibration class as C2; the PR itself reaches no Voynich application. | Medium | Only if solver work resumes (C2 was negative). |
| 8 | Open-vocabulary segmentation and merge correction (PR #4, #5) | Engineering increments, no Voynich trial, no retained improvement. | Medium | Not a priority for the assault. |
| 9 | Voynich Decrypt catalogue (PR #6) | 541 fiches cannot be verified from here; literature role only. | Low | Cross-check its headline sources against E2's list. |

### B. For the repository (open items a maintainer must still decide)

| Rank | PR | Action remaining |
|---|---|---|
| 1 | #8 | Most substantive external contribution; 4 Copilot points were accepted and fixed by the author - maintainer should verify and merge or close. |
| 2 | #7 | Large additive audit (7,249 lines); needs a maintainer review of its verification command and claims. |
| 3 | #1 | Foundation of the phase stack (draft, 255,585 additions, mergeable_state unknown); review first if the phase series is to land. |
| 4 | #2 | Depends on #1; no independent action before #1. |
| 5 | #3 | Starts a second stack on a methods branch; review after the #1-#2 chain. |
| 6 | #4 | Depends on #3. |
| 7 | #5 | Depends on #4. |
| 8 | #6 | Simple link addition; lowest scientific weight, quickest merge. |

## Mapping to our waves (summary)

| PR | Our coverage | Waves/studies |
|---|---|---|
| #1 | Partial | w1 c1-naibbe; w2 c2-solver, e1-bounds; w7 e4-decisive |
| #2 | Covered in substance | w2 e1-bounds; w3 c5-schwartz; w5 b8-neighbors, c7-ciphers; w7 g2, g3 |
| #3 | Partial | w1 c1-naibbe; w2 c2-solver |
| #4 | Partial | w1 c1-naibbe; w2 c2-solver |
| #5 | Partial | w1 c1-naibbe; w2 c2-solver |
| #6 | Partial | w1 e2-lit |
| #7 | Largely covered (MZ, HMM gap) | w2 b6; w5 b8; w7 g1, g2, g3; w8 h1, h2, h3 |
| #8 | Partial | w2 e1-bounds; w3 c4-battery, c5-schwartz; w5 b8, b9, c7; w7 g1, g3; w8 h1, h2 |
| #9 | Not applicable | (documentation; merged) |

## Limits

- Unauthenticated API (60 requests/hour); snapshots are complete for this repo at fetch time.
- `mergeable_state: unknown` means GitHub had not computed mergeability - it is not a
  conflict verdict.
- The external repositories behind #6-#8 were not independently verified here; only the
  PR text, the review discussion and the host docs they modify were read.
- There is no issue discussion to read: the repository has never had an issue.
