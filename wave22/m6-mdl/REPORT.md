# M6 — Minimum-description-length comparison

Workstream M6, wave 22, Voynich assault. 2026-12-17. All source workstreams were read-only; this report and its analysis artifacts are confined to wave22/m6-mdl. No word in Beinecke MS 408 is assigned a meaning.

## Résumé (français)

Aucun modèle évalué ne reproduit le profil conjoint des anomalies. Le chiffrement contextuel BCH est le moyen le plus compact testé pour fabriquer S_dep seul (28 entrées donnent un point proche de 0,18; 29 dépassent le seuil), mais il manque les contraintes d’entropie et de position. La chaîne sur 476 gabarits ajuste S_dep en tant que plafond descriptif, au prix d’une table apprise sur les données. Les résultats d’abréviation sont incomplets; aucun gagnant MDL explicatif n’est établi.

## Scope and registered comparison

M6 was registered in PRE-REGISTRATION.md before reading the remaining M3/M4 outcomes and before making this cross-family matrix; M1, M2, and M5 reports were already known as context. The registered scalar target is S_dep = 0.180 bits with a ±0.020-bit window. A full-profile hit additionally requires, on a common corpus and pipeline, F4 ≥ 0.10, F7b ≥ 0.0113, h2 ≤ 2.60, and |F5| ≤ 0.081. Missing or non-comparable coordinates are not passes.

The upstream studies do not provide a common held-out glyph-level likelihood or complete code length. Accordingly, the table reports auditable native burdens—key symbols, rule counts, state/template support—and does not pretend those units are commensurate bits. Formal two-part MDL would require L(model/key/training data) + L(held-out text | model); that comparison is unavailable here. The evidence inventory and threshold checks are in data/evidence.json, data/analysis.json, and src/compare_mdl.py.

## Comparison

| Family / tested variant | S_dep result against 0.180 ± 0.020 | Auditable added description burden | Joint-profile verdict |
|---|---|---|---|
| Natural-language prose (Caesar Latin reference) | 0.0319; misses by 0.1481 bits | One 20,547-word, 2,152-line reference corpus; no fitted language generator, lexicon/grammar code, or total MDL was measured | Fails: F4=0.0288, F7b=0.0026, h2=3.1377; F5 not reported in M5 |
| Ordinary verbose cipher (Naibbe/Timm references; M5 simple homophonic control) | Naibbe 0.0043; Timm 0.0055; homophonic maximum 0.0337 over K=24–384 | Homophonic key range K=24–384; tested homophony cannot lift Latin S_dep toward 0.18 | Fails S_dep; simple substitution/homophony is data-processing limited |
| Context-dependent verbose cipher (M5 BCH) | K=28 path point 0.1772 is nominally inside the M6 window, but uses 199 shuffles and lacks a 999-shuffle remeasure. M5’s first confirmed ≥0.18 point is K=29, 0.2418 on 999 shuffles, which overshoots the M6 window | 28–29 glyph-key entries (24 base plus 4–5 refinements), plus context-class rule and plaintext-stream assumptions; smallest explicit key-like scalar construction | Not a full-profile hit: at K=29, h2=3.0985 and F7b=0.0028. The code demonstrates that S_dep can be manufactured, not that it explains the manuscript |
| Independent template grammar (M2 TPL-MARG / COND / POS) | Approximately 0 bits (−0.0000 to −0.0027); misses target | 29 onsets, 31 suffix classes, 2,101 stems, 476 observed templates; fitted slot/stem distributions | TPL-POS matches position NMI approximately (0.0097 vs 0.0107) but has h2=2.719 and no S_dep |
| Template-transition chain (M2 TPL-CHAIN ceiling) | 0.1890 ± 0.0035 across 20 replicates; within scalar window | 476 template states; empirical first-order transition table with thousands of counts and up to 476×476 = 226,576 possible cells, estimated on the evaluated ZL corpus | Not an explanatory win: explicitly an observed-data ceiling; h2=2.728 exceeds the registered bound. It is an inter-word bigram table, not an independent slot grammar |
| Position-state Markov (M3 S5) | Full-size ZL S5-rand sensitivity: −0.0021, 95% replicate interval [−0.0035, −0.0006], n=100; far from target | Five position states, a constrained state-transition matrix, and emissions over a 7,009-word vocabulary (at most about 35,045 state-word weights) | Position information is reproduced, but boundary dependence is not. The registered 20k ZL S5 run is missing; full-size and IT/LATIN outputs are only qualified evidence |
| Abbreviation (M4 Latin rules + re-expansion) | No valid S_dep result | 17 ordered rewrite rules (6 whole-form, 8 suffix, 2 prefix, 1 suspension), nine marks, and a re-expansion/alphabet mapping | Not assessed, not a negative: no REPORT or result file; Caesar runner records eight attempts with rc=137, and run.log is empty |
| Shape-sandhi / ligature (M1) | Observed M2 share is −0.082 in ZL and −0.066 in IT; maximal documented-M2 merge sensitivity reaches only 0.065 bits | Four non-identical shape-compatible core pairs plus a merge operation; the shape-specific core has only five observed events | Too small to explain the anomaly: the registered half-target bound is 0.09 bits. The broader M3 family can reach 0.18–0.20 only under copy/resolve models with the wrong pair profile |

The position and template studies use related but not identical token filters; their numbers are therefore reported with the source scopes rather than treated as exact replication estimates. Full-profile criteria not measured by an upstream study remain unassessed. No candidate has a common held-out evaluation of every coordinate.

## Controls and negative results

- M1 reproduces the E1 references (ZL 0.1800, IT 0.1657, Latin 0.0319); its parser has zero B1 mismatches and the pure-shuffle control is 0.0004. Its family-injection control narrowly misses its 0.80 threshold (0.769), and its shape-specific core is underpowered. The report retains the initially ineffective copy-on-M2 control and its preregistered amendments.
- M2’s unigram zero control is near zero. Its preregistered whole-word COPY positive control failed (−0.0014); the post-hoc edge-coupling injection succeeds (0.2876 ± 0.0043). TPL-CHAIN is explicitly a ceiling. Independent templates do not generate S_dep.
- M3 KAT-1 (S3-fixed −0.0029, interval [−0.0050, −0.0011]) and KAT-2 (20k observed ZL S_dep 0.1727 vs registered 0.1728 ± 0.005) pass. Its run log stops during S3-sticky at 100/200; NC-1 and LAD-1 outputs and the primary 20k S5-ZL result are absent. The full-size S5 result is a sensitivity, not a substitute for that missing primary run. The secondary unconstrained S5 raw-MI envelope (0.2702 vs observed raw MI 0.2059) also prevents claiming that every conceivable position-state transition matrix is mathematically impossible.
- M4 has no complete known-answer or hypothesis result; the partial rule-application tally is not a statistic and must not be read as evidence for or against abbreviation.
- M5 identity substitution reproduces Latin S_dep=0.0319 and its C7 metric cross-check differs by at most 0.0003. Simple homophonic keys never exceed 0.0337. A preregistered V-WORD expectation was refuted (0.0982 vs <0.06); this remains in the record. At BCH K=29, the joint profile still misses h2 and F7b.

## Verdict

**No tested family reproduces the full anomaly profile, so there is no eligible MDL winner.** The least-cost *candidate for S_dep alone* is the M5 context-dependent verbose cipher: its reported key is only 28–29 glyph entries, far smaller than a 476-template transition table. But its only symmetric-window point (K=28, 0.1772) is an unconfirmed 199-shuffle path estimate; its 999-shuffle K=29 point overshoots, and both measured profile coordinates at K=29 fail. The only validated scalar-window match in the inventory is M2 TPL-CHAIN, but it is a same-data descriptive ceiling with a large transition table. Thus BCH is a compact construction, not a parsimonious explanation of the manuscript; a literal bitwise MDL ordering is not supported by these data.

## Evidence that would separate the two scalar-only candidates

There are no two full-profile candidates. If “top two” means BCH versus the template-chain ceiling as scalar constructions, freeze each model after training on a designated set of folios, then test on disjoint held-out folios using one parser and all anomaly coordinates. Charge BCH for its complete reversible codebook/context rule and required plaintext assumptions; charge the chain for a sparse-coded 476-state transition table and its training data. Compare total held-out codelength, not just S_dep, and require the preregistered ≥10-bit advantage with a bootstrap interval excluding zero. A paired plaintext/ciphertext witness or other independent known-plaintext evidence would be more decisive for BCH than a fit to summary statistics alone.

## Files

- PRE-REGISTRATION.md — registered gates and MDL accounting.
- data/evidence.json — upstream values, controls, sources, and complexity proxies.
- data/analysis.json — computed threshold classifications.
- src/compare_mdl.py — reproducible M6-only gate script.
