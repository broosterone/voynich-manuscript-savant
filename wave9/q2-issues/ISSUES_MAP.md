# ISSUES_MAP.md - alxbouchard/voynich-research: issue and PR triage

Workstream Q2, wave 9, *Voynich assault*, 2026-12-16. Every entry below was fetched
read-only from the public GitHub REST API and is snapshotted under `data/`
(`issues_open.json`, `issues_all.json`, `pr_N.json`, `pr_N_body.md`,
`pr_8_comments.json`, `pr_8_reviews.json`, `tree_main.json`).

## Counts

- **Issues ever (open or closed): 0.** The repository has issue templates
  (`.github/ISSUE_TEMPLATE/discriminating-test.md`, `missing-source.md`) but no issue
  has ever been filed (`data/issues_all.json`: 9 entries, all with `pull_request`).
- **Pull requests: 9 total** - **8 open** (#1-#8), **1 merged** (#9, merged
  2026-12-15T07:57:34Z).
- Of the 8 open PRs: **5 drafts** (#1-#5, all by the maintainer `alxbouchard`, stacked in
  two chains) and **3 external** contributions (#6-#8).
- **Discussion:** only #8 has any (1 issue comment, 1 Copilot review, 4 inline review
  comments). All other open PRs have 0 comments and 0 reviews.
- Repository at `main`: 13,111 tree entries (`data/tree_main.json`).

Mapping labels below: **Covered** = a wave tests the same claim in substance;
**Partial** = a wave tests related claims but not the specific one;
**Not covered** = no wave addresses it.

---

## Open pull requests

### #1 - Phase 18 : tester les clés selon la position dans les mots

- Author `alxbouchard`, opened 2026-10-30, **draft**, `main` <- `codex/phase18-position-keys`,
  3 commits, +255,585 / -13, 325 files, `mergeable_state: unknown`.
- **What is asked:** add two permutation solvers (separate tables at word-initial vs
  word-final positions), calibrate them, compare on held-out pages, with an illustrated
  report and reproduction files. 16 synthetic controls recover 99.9926-99.9954% of
  held-out letters. On the Voynich only the final-position/Latin-model combination meets
  the pre-set exploratory criterion: +1.0038 and +1.1996 bits per window for ZL/A and
  ZL/B, beyond all 19 mixtures; gains also positive for IT/A and IT/B. No translation is
  claimed. Protocol and optimiser frozen before calibration.
- **Status:** open, unreviewed draft. The author states no phase 19 had run when #1 was
  written (superseded by #2).
- **Our coverage:** **Partial** - wave1/c1-naibbe (Naibbe implementation),
  wave2/c2-solver (solver calibration on Naibbe: **NOT VALIDATED**, 3.5% held-out token
  accuracy vs 60% required), wave2/e1-bounds (mixture controls, MDE), wave7/e4-decisive
  (which tests would be decisive). The position-dependent key tables themselves are not
  replicated by us.

### #2 - Phase 19 : le signal des finales apparaît aussi sans message

- Author `alxbouchard`, opened 2026-10-30, **draft**, `codex/phase18-position-keys` <-
  `codex/phase19-message-free`, 2 commits, +291,022 / -12, 397 files, `mergeable_state: clean`.
- **What is asked:** test whether the phase-18 final-position/Latin signal survives
  message-free generators. With the criterion fixed before computing, 4 of 6 new Markov
  generations and the published Timm-Schinner sample reproduce it; the 2 Markov failures
  are kept. Explicitly "does not prove the manuscript is meaningless", no translation.
  Depends on #1 (stacked), internal controls only (3 draws per template).
- **Status:** open, unreviewed draft.
- **Our coverage:** **Covered in substance** - wave2/e1-bounds and wave5/b8-neighbors use a
  Timm/Schinner-style self-citation control, Latin and Naibbe; wave3/c5-schwartz
  replicates a known writing procedure; wave5/c7-ciphers tests generator and cipher
  families; wave7/g2-suffix-grammar and g3-positional-null test the same "structure
  beyond generators" question. Verdicts: no generator family reproduces the anomaly
  profile (C7), the suffix matrix is indistinguishable from Latin/Italian prose (G2),
  position-only generation gives zero MI (G3).

### #3 - Phase 20 : contrôles à clé inconnue, seuil de segmentation non atteint

- Author `alxbouchard`, opened 2026-10-30, **draft**, `codex/research-methods-20261030` <-
  `codex/phase20-joint-segmentation`, 3 commits, +15,307 / -8, 235 files, `mergeable_state: clean`.
- **What is asked:** calibrate key search before applying it to the Voynich: 12 bijective
  Latin and Italian substitutions without spaces, key unknown to the solver, then
  transfer each key without refitting to a second passage. Exact-segmentation arm
  restores 5,983/6,028 held-out letters (99.25%) and improves space F1 in 11/12 cases
  over greedy segmentation, but **only one control satisfies both thresholds at once
  (95% letters and 0.90 spaces), so there is no application to the manuscript**.
  Documented failures: the incomplete dictionary and a mistaken score preference.
- **Status:** open, unreviewed draft, stacked on a methods-audit branch.
- **Our coverage:** **Partial** - wave2/c2-solver is the same class of pre-application
  calibration (Naibbe, not bijective substitution); wave1/c1-naibbe supplies the control
  corpus. Our C2 was also negative, which is consistent with this PR's conclusion.

### #4 - Phase 21 : modèle de mots inconnus et douze nouveaux contrôles

- Author `alxbouchard`, opened 2026-10-30, **draft**, `codex/phase20-joint-segmentation` <-
  `codex/phase21-open-vocabulary`, 2 commits, +22,969 / -11, 237 files, `mergeable_state: clean`.
- **What is asked:** allow whole unknown words, scored by spelling, length and a lexical
  class learned on training corpora only. 24 old passages develop 16 settings; 12 new key/
  passage pairs are then tested. On them the open model improves space F1 in 12/12
  (mean 0.8941 vs 0.6556) and passes both thresholds in 5/12 vs 0/12 for the closed model;
  6,015/6,024 letters restored (99.85%). Six Latin controls still fail the space
  threshold. **No Voynich trial.** Trade-off kept: fewer superfluous cuts (1,302 -> 104)
  but more missed separations (71 -> 140).
- **Status:** open, unreviewed draft, stacked on #3.
- **Our coverage:** **Partial** - same calibration-gate context as #3 via wave2/c2-solver
  and wave1/c1-naibbe; the open-vocabulary segmentation model itself is not replicated.

### #5 - Phase 22 : correction prudente des fusions, sans gain sur les nouveaux transferts

- Author `alxbouchard`, opened 2026-10-30, **draft**, `codex/phase21-open-vocabulary` <-
  `codex/phase22-conservative-boundaries`, 2 commits, +47,888 / -11, 158 files,
  `mergeable_state: clean`.
- **What is asked:** keep phase-21 keys and boundaries, allow extra cuts supported by
  letter context and exact segmentation. On 12 new transfers **nothing changes** (126
  missed boundaries and 103 false cuts before/after; 6,008/6,026 letters, 99.70%; both
  thresholds in 6/12). One merge fixed but two false cuts added on the tuning passages,
  so the correction is **not retained as an improvement, and no Voynich trial is run**.
  An addendum declares a launcher added after the results to fix a module-name clash.
- **Status:** open, unreviewed draft, stacked on #4.
- **Our coverage:** **Partial** - same calibration-gate context (wave2/c2-solver,
  wave1/c1-naibbe); nothing specific to merge/boundary corrections.

### #6 - Référencer les recherches de Voynich Decrypt, leurs résultats et les corrections

- Author `DenisSergeevitch`, opened 2026-12-13, non-draft, `main` <- `docs/naibbe-et-copie`,
  2 commits, +60 / -0, 2 files (`docs/VEILLE_2026-12.md` and a new navigation page).
- **What is asked:** add a link in the veille and a short page pointing to an external
  catalogue: 541 fiches, 513 Voynich dossiers July-October 2026, 1 documentary check on the
  Yale report, 27 exploratory scripts from 2025, 3 dossiers without a verifiable result.
  The author states no decipherment was validated and that the fiches do not contain all
  the code needed for replication. Highlights that overlap the host repo: Naibbe/key
  search, copy and memory, herbaria legends, image measurements.
- **Status:** open, unreviewed, maintainer can modify. No CI discussion.
- **Our coverage:** **Partial** - wave1/e2-lit surveyed 2024-2026 Voynich literature
  (arXiv/Crossref/press), which is the same "external literature" role. The 541-fiche
  catalogue cannot be verified from here and is not something our project tests.

### #7 - Add independent offline distributional grammar & generator audit

- Author `marceloadryao` (contributor "stolenangel"), opened 2026-12-14, non-draft,
  `main` <- `contrib/distributional-grammar-audit`, 1 commit, +7,249 / -0, 6 files
  (purely additive `research/2026-12-14-distributional-grammar-audit/`).
- **What is asked:** an offline audit against `fabriquer4.py` and controlled Latin
  (syllabification, Naibbe-style verbose slots), on ZL3b and IT2a, seed 42:
  1. out-of-sample HMM sequential gain over unigram: Voynich B +0.0453/+0.0595 bits,
     8-10x `fabriquer4.py` (+0.0059) and 3x Naibbe slots (+0.0186); Currier A negative;
  2. line-break collapse of sandhi and Brown MI (~6x fabriquer4 intra-line), **yet**
     adjacent 2-char suffix agreement persists across line breaks (1.22x -> 1.21x,
     z=+14.8/+3.3 in Voynich B), while fabriquer4 (0.94x -> 0.85x) and Naibbe
     (0.92x -> 0.81x) stay below 1;
  3. folio-order-independent Montemurro-Zanette I_MZ: 0.313-0.362 bits in Voynich B,
     3.3-3.8x fabriquer4 (0.095), Naibbe -0.003;
  4. morphological transition laws: 9 hard forbidden suffix->next-prefix transitions in
     Voynich B (0 in fabriquer4), `qo-` two-pole rule (-edy -> qo- 1.97x, z=+26.0 vs
     -aiin/-or/-ar/-al x-> qo- 0.29-0.38x), line-final -am/-m 7.7x, CH->QO->CH->QO skeleton
     126x over 41 folios.
  Verification: one offline command (`python3 -B ... --verify`), claimed deterministic
  against `summary.json`. AI assistance disclosed.
- **Status:** open, unreviewed, mergeable_state unknown.
- **Our coverage:** **Largely covered but with named gaps** - wave2/b6-line-grammar
  (position classes vs three generator controls), wave5/b8-neighbors (class-driven,
  local dependence vs Latin/Naibbe/Timm-Schinner), wave7/g1-position-dependence
  (position does not explain the 0.18-bit dependence; residual 0.196 bits, share 1.05),
  wave7/g2-suffix-grammar (suffix transition matrix indistinguishable from Latin/Italian),
  wave7/g3-positional-null (position-only generator gives zero MI), wave8/h1-line-filling
  (line-filling mechanics explains almost none of the line structure), wave8/h2-length
  (length explains only 14%; NOT LENGTH-MEDIATED), wave8/h3-gc (GC replicates G1/G3).
  **Not covered:** the Montemurro-Zanette I_MZ test, and the exact held-out HMM gain
  statistic (our dependence measures are plug-in MI, not held-out HMM likelihood).

### #8 - Veille : référencer le banc dual ZL/IT, les seuils anti-apophénie et les tests de super-unicité

- Author `JF10R`, opened 2026-12-15, non-draft, `main` <- `docs/veille-banc-dual-super-unicite`,
  2 commits, +4 / -0, 1 file (`docs/VEILLE_2026-12.md`), 1 issue comment, 1 Copilot review,
  4 inline review comments.
- **What is asked:** add a bibliographic entry + source link for an external reproducible
  repository (JF10R/voynich, GPU CUDA/PyTorch) that claims:
  - anti-apophenia calibration on 40 historical treatises and a 25-language screen: best
    order-1 Markov on peeled skeletons (+0.121 bit/tok) beats every Voynich stream;
    `NEG_CTRL_G7_NULL` covers 58.81% of characters with medieval Latin words;
  - a GPU super-unicity transducer (Skip-PPMI + Gromov-Wasserstein, EM annealing,
    Alberti registers, volvelle): pierces 12/18 planted regimes but yields 0 validated
    candidates above `NEG_CTRL_SKIP_MARKOV` on double validation ZL3b+IT2a;
  - a 6-layer MDL automaton, language-free generator G9 and causal axes C1-C4 on 17
    out-of-sample Currier-B signatures: G9 11/17 (2.45 sigma) joins G8b (11-12/17);
    inter-line continuity null and ~0 bit loss when shuffling lines within a paragraph;
    ~90% of MI carried by seams; OOV jump +0.32..+0.35 bit/char on fresh hapax;
    Skip-PPMI spectrum 57 (ZL_B)/101 (IT_B) of 159 above null, 44-50 for G9, 0 for
    H=8..16 homophonic ciphers; logBF +4.19 (ZL_B), +5.61 (IT_B) against homophonic
    ciphers but does not separate G9 from a 24x24 language-free table (+3.76);
    fitted automata have 464-491 parameters vs 538 for G9.
  No decipherment claimed (`strict_gate_passes = 0`).
- **Status:** open. Copilot review (2026-12-15T00:40:19Z) raised 4 low-severity wording
  issues (character coverage presented as word share; over-generalisation to the 40
  treatises; G9 parameter attribution; rank-20 truncation presented as final). The author
  replied 2026-12-15T01:02:43Z accepting all four and correcting them at source
  (JF10R/voynich@648004d), weakening the G9 claim after the un-truncated recount.
- **Our coverage:** **Partial** - wave2/e1-bounds (statistical bounds and null controls),
  wave3/c4-battery (10-feature fingerprint), wave3/c5-schwartz (known-generator
  replication), wave5/c7-ciphers (cipher vs generator families), wave5/b8-neighbors,
  wave5/b9-paragraph-chain (inter-paragraph dependence), wave7/g1 and g3, wave8/h1 and
  h2. **Not covered:** the 40-treatise/25-language anti-apophenia null suite, the
  super-unicity transducer, the MDL automaton / 17-signature bench, and the Skip-PPMI
  spectrum.

---

## Closed / merged

### #9 - Relier l'index des phases 18 à 22 au code du 30 octobre 2026

- Author (Tyler Matthew Harris, per body), opened 2026-12-15T07:27:48Z, **merged**
  2026-12-15T07:57:34Z, 1 commit, +2 / -0, 1 file (`docs/PHASES.md`).
- **What is asked:** add five links in `docs/PHASES.md` to find `voynich_phase18/src/experiment.py`
  and the code of phases 19-22. Documentation only; no computation rerun.
- **Our coverage:** **Not applicable** (documentation, not research).

---

## Summary table

| # | Title (short) | Author | State | Draft | Our coverage | Waves |
|---|---|---|---|---|---|---|
| 1 | Phase 18 position keys | alxbouchard | open | yes | Partial | w1 C1, w2 C2/E1, w7 E4 |
| 2 | Phase 19 message-free signal | alxbouchard | open | yes | Covered in substance | w2 E1, w3 C5, w5 B8/C7, w7 G2/G3 |
| 3 | Phase 20 unknown-key controls | alxbouchard | open | yes | Partial | w1 C1, w2 C2 |
| 4 | Phase 21 open vocabulary | alxbouchard | open | yes | Partial | w1 C1, w2 C2 |
| 5 | Phase 22 conservative merges | alxbouchard | open | yes | Partial | w1 C1, w2 C2 |
| 6 | Voynich Decrypt catalogue | DenisSergeevitch | open | no | Partial | w1 E2 |
| 7 | Distributional grammar audit | marceloadryao | open | no | Largely covered (MZ, HMM gap) | w2 B6, w5 B8, w7 G1/G2/G3, w8 H1/H2/H3 |
| 8 | Dual bench / anti-apophenia / super-unicity | JF10R | open | no | Partial | w2 E1, w3 C4/C5, w5 B8/B9/C7, w7 G1/G3, w8 H1/H2 |
| 9 | Phase 18-22 docs links | (Tyler M. Harris) | merged | - | Not applicable | - |
