# M6 pre-registration — minimum-description-length comparison

Workstream M6, wave 22, Voynich assault. Registered 2026-12-17 before inspecting the remaining M3/M4 outcomes and before constructing the comparison matrix. The M1, M2, and M5 reports had already been consulted to establish the scope and common target; this is a comparative synthesis, not a claim that the earlier experiments were blinded to M6.

No word in Beinecke MS 408 is assigned a meaning. M6 only compares mechanism families already tested or described in M1–M5. Source analyses are read-only; all M6 files stay in this folder.

## Question and primary endpoints

Which tested family can reproduce the boundary-dependence anomaly, and what is the smallest *documented* additional rule/key burden among those that do? Do not confuse a fit to one statistic with an explanation of the joint anomaly profile.

- Primary scalar target: within-line boundary dependency S_dep = 0.180 bits (ZL/E1). A model is an S_dep hit only when its validated mean is within ±0.020 bits of 0.180 on the stated comparable pipeline. Preserve the upstream report's corpus, tokenizer, and estimator; do not treat unlike pipelines as exact replications.
- Full-profile hit: only if one frozen model, measured on the same corpus/pipeline, hits S_dep and all four pre-existing C7 profile criteria: F4 ≥ 0.10, F7b ≥ 0.0113, h2 ≤ 2.60, and |F5| ≤ 0.081. Report the separate position-grammar statistic V≈0.11 as context, not as a substitute for those criteria. Missing or non-comparable coordinates are “not assessed,” not passes.
- A model whose construction is explicitly an oracle/ceiling or is tuned and evaluated on the same observations may be listed as a constructive upper bound, but cannot count as an explanatory full-profile win.

## Complexity / MDL accounting (registered)

Use two-part MDL conceptually: L(model/rules/key/training information) + L(residual data given model). For this retrospective synthesis, report only auditable upstream complexity quantities: literal finite-key symbols, number of explicit rewrite rules, state/slot counts, lexicon/template/transition-table support, and required external corpus or semantic assumptions. State exactly what is counted and what is omitted. Keep native units side-by-side; do **not** convert “one rule” and “one glyph key entry” into a falsely precise common bit score.

Where an exact code length is unavailable, label the result a complexity proxy / partial order, not a measured MDL score. A family is eligible for a parsimonious explanatory win only if it passes its controls and the full-profile fit; among eligible models, choose the shortest complete two-part code only if the held-out code-length advantage over the runner-up is at least 10 bits and its bootstrap interval excludes zero. If no model passes the full-profile gate or complete costs are incomparable, record “no MDL winner”; a least-cost S_dep-only construction may be named separately.

## Controls and integrity checks

Before crediting any family, report its native known-answer / negative controls and failures, without silently repairing or omitting them: (1) M1 reproduction of the E1 ZL/IT/Latin S_dep values, parser cross-check, and shuffle/synthetic controls; (2) M2 zero-dependence unigram and the template-chain ceiling/control (distinguish independent templates from word/template transitions); (3) M3 shuffled-line negative control and word-Markov ladder control; (4) M4 ZL and Caesar S_dep checks, Timm reference, and any abbreviation/shuffle checks specified in its registration; (5) M5 identity-substitution invariance and C7 metric cross-check. Failed, underpowered, truncated, post-hoc, or non-comparable results remain explicitly qualified.

## Decision and interpretation

Rank only the six requested families—natural-language prose, verbose/context cipher, template grammar, position Markov, abbreviation, and shape-sandhi—by (a) whether they reach the scalar target, (b) whether the *joint* profile is established, and (c) their observed mechanism-specific description burden. Distinguish a low-complexity failure from a low-complexity explanation. Never infer that a successful artificial construction is historically or semantically true.

For any top-two explanatory candidates, the decisive follow-up is a pre-registered, common-tokenizer test with rules/key frozen on training pages and evaluated on disjoint held-out pages/sections. Include full model/key and training-data costs, held-out glyph-level codelength and all profile coordinates; remove oracle ceilings. Treat a ≥10-bit held-out advantage with interval excluding zero as decisive under this registration.
