## 4. The constraint set any future hypothesis must satisfy

Hard constraints [H] are replicated in at least two transcriptions, or proven order-invariant, or both. Soft [S] are single-transcription, single-control or model-dependent. Every family must explain all of K1-K9 at minimum; K10-K22 further narrow the mechanism.

| # | Constraint | Effect size (numbers) | Source | Level |
|---|---|---|---|---|
| K1 | Low h2 with normal H1 | h2 2.225 ZL / 2.231 IT; **lowest of 12** historical texts (2.830-3.286); H1 3.859 vs Naibbe 3.870 | wave3/c4-battery; wave1/c1-naibbe; wave12/p-historical-nulls | [H] |
| K2 | Uniquely high within-line glyph-boundary dependence | S_dep 0.180 ZL / 0.166 IT / 0.206 GC mapped; Latin 0.032, Naibbe 0.004, Timm 0.006; survives position (share 1.05), length (14%), packing (0%), inventory (0.178-0.200), disputed lines (0.172) | wave2/e1-bounds; wave8/t-audits; wave7/g1; wave8/h1-h2; wave8/h3-gc | [H] |
| K3 | Position grammar at two scales | line V 0.1127/0.1214/0.1039 (5x generators); paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); reverse I(position; word identity) Delta 0.172 vs Latin 0.016 | wave2/b6-line-grammar; wave4/b7-paragraphs; wave7/g1 | [H] |
| K4 | Section-linked vocabulary | 205 ZL-significant; 183/734 ZL, 189/705 IT, 199/705 GC native; Spearman 0.878-0.989; page-permutation max 16-33 | wave3/b5-sections; wave4/c6-robustness | [H] |
| K5 | Robust two-register split (Currier A/B) with different statistics | GMM k=2 ARI 0.857, split-half 0.896, cross-transcription 0.979; AUC 0.992; B S_dep 0.241 vs A 0.121; B h2 2.03 vs A 2.30 | wave4/d4-scribes; wave2/e3-replication; wave8/t-audits | [H] |
| K6 | Weak word-level order information | G 0.046 vs Latin 0.443; no lag-2 (-0.001, p 0.588); no paragraph chain (0.0047, p 0.230); 0/65 PMI pairs (Latin 17/20); suffix capture C 2.66/3.25 | wave5/b8-neighbors; wave5/b9-paragraph-chain | [H] |
| K7 | Labels and diagrams carry no demonstrated key | R 55 vs null 58.88, p 0.9993; no cross-diagram token; no label-object link beyond page style; no word-colour/size link | wave3/b3-labels; wave1/b2-zodiac; wave21/q60; wave20/q59 | [H] |
| K8 | No tested production family reproduces the fingerprint | 7 cipher/generator families, 0 pass the joint criteria; Schwartz S_dep -0.003; line-packing generators ~0; positional generator -0.003 vs 0.173 observed | wave5/c7-ciphers; wave3/c5-schwartz; wave8/h1; wave7/g3 | [H] |
| K9 | The dependence is not mediated by position, length, packing or transcription | shares 0.95-1.07; length 14.1%; packing 0.8-10% of register, none of S_dep; GC and agreeing lines replicate | wave7/g1; wave8/t-audits; wave8/h1-h2; wave8/h3-gc | [H] |
| K10 | Within-word order is not exchangeable | S127 family refuted: bag channel G 0.038 ZL / 0.025 IT vs >= 0.44 for every language tested; uniform shuffle rejected (X2/df 74 vs 1.03 calibration) | wave18/q36 | [H] |
| K11 | Stable sign identity | skill +0.396 ZL / +0.401 IT / +0.267 GC (EVA); +0.126/+0.108 in units; Hebrew plain +0.130/+0.125; homophones k=2 +0.044..+0.072; per-word permutation ~0 | wave10/q38-stable-sign | [H] |
| K12 | Message-free generators match F4 but not F7 | word-bigram F4 0.179 vs 0.184, F7 0.0004 vs 0.0147; bag generator matches all order-free statistics exactly | wave20/q58 | [H] |
| K13 | "No message" is unrefutable from text without a complexity bound | formal propositions (lookup generator; bag generator; model-class dependence) | wave20/q58 | [H] |
| K14 | Glyph-level HMM gain is cipher-like | +1.647 ZL vs Naibbe +1.699 (0.052 apart), Latin +0.715, Italian +0.720 (about 0.9 apart); word level unvalidated (controls fail) | wave10/p-hmm-gain | [H] |
| K15 | Lexical clustering (I_MZ) is high but topic-explainable | ZL +0.257, IT +0.290 vs Latin +0.140, Italian +0.109, Naibbe -0.032; language-free topic model +0.208 | wave10/p-mz-test | [S] |
| K16 | Edge-glyph coupling is generic and weakest here | ZL 0.240 vs Latin 0.580; historical min 0.513 vs Voynich 0.249 (lowest of 12) | wave2/e1-bounds; wave12/p-historical-nulls | [H] |
| K17 | Line-final -dy is register-dependent | pooled OR 0.838 (ZL, p 1.3e-4); Currier A 2.186 vs B 0.695 | wave2/e3-replication | [H] |
| K18 | Line end is a morphological, not metrical, slot | syllables V 0.079; last-two-chars V 0.341 (prose 0.045, hexameter 0.209); N_eff 17.6 vs 4.7 hexameter | wave6/b10-meter | [H] |
| K19 | The space layer is well determined | 93.4% boundary agreement ZL/IT; recovery F1 0.776/0.752 vs Latin 0.652/Italian 0.646; boundary entropy +0.931 bits | wave21/q63 | [H] |
| K20 | No object or colour key in labels or words | label-object association at page-style level only; no word linked to colour or drawing size | wave21/q60; wave20/q59; wave3/b3-labels | [H] |
| K21 | Homophonic ambiguity is intrinsic to the Naibbe family | any 2+ homophones/letter over 25 EVA signs is ambiguous at plaintext length 1; 57.8% of ZL word types ambiguous (median 2 decodings) | wave12/p-super-unicity | [S] |
| K22 | Multi-spelling repertoire is not excluded | R not invariant; edit-1 merge of Latin reaches R 0.984 vs Voynich 1.042-1.163; context interchangeability Delta 0.050 ZL / 0.055 IT vs Latin 0.006 / Italian 0.013 | wave10/q57-multi-spelling | [S] |

Caveats that must travel with the table: K3's position NMI is line-model dependent (percentile 72.7-90.9 with source lines instead of 100 under matched line lengths) (wave12/p-historical-nulls); K11's Hebrew affinity is unit-convention dependent (rank 36-39 in merged units) (wave18/q39); K2 is a property of whole-glyph identities (a stroke-minimal inventory collapses it to 0.071) (wave8/t-audits).

## 5. Five most surprising established facts

Judgment call of the matrix author; effect sizes as in the cited reports.

1. **The within-line glyph-boundary dependence is uniquely high and unexplained.** S_dep = 0.1800 bits (ZL; 0.1658 IT, 0.2063 GC mapped): 5.7x Latin prose (0.0318), 42x the Naibbe cipher (0.0043), 33x the Timm generator (0.0055). It survives conditioning on position classes (residual share 1.05), exact lengths (14% explained), line packing (none), glyph inventory and ZL/IT disagreement. No cipher or generator comes within 12x on position NMI (best 0.0019 vs 0.0226) (wave2/e1-bounds; wave8/t-audits; wave5/c7-ciphers).
2. **Paragraphs open with gallows words.** 82.2% of paragraph-initial words are gallows-initial (p 331, t 169, k 77, f 31) vs 8.7% of continuation line starts: OR = 48.5 (95% CI 38.7-59.9) against a null mean of 3.03; IT replicates at OR 45.9 (wave4/b7-paragraphs).
3. **The text sits at two opposite extremes of the historical distribution at once.** h2 = 2.207 is the lowest of 12 European historical texts (range 2.830-3.286) while within-line boundary MI = 0.184 is the highest (max other 0.141): no natural text is simultaneously this compressible and this locally dependent (wave12/p-historical-nulls).
4. **The expected edge-coupling anomaly is reversed.** The Voynich's edge-glyph coupling (0.249) is the lowest of the 12 texts, below the historical minimum (0.513) and half of it, while Latin prose reaches 0.580 - so edge coupling is a generic property of natural language and the manuscript is unusually weak in it (wave2/e1-bounds; wave12/p-historical-nulls).
5. **At glyph level the sequential gain equals a verbose cipher, not a language.** The validated HMM gain is +1.647 bits/letter (ZL), 0.052 bits from Naibbe (+1.699) and about 0.9 bits above both Latin (+0.715) and Italian (+0.720) (wave10/p-hmm-gain).

Runners-up: stable sign identity in the plain-Hebrew band (+0.126 in units vs +0.130 Hebrew) (wave10/q38-stable-sign); word-level Markov gain exactly Naibbe's (0.046 vs 0.046, p 0.87) (wave5/b8-neighbors); a message-free word-bigram reproducing F4 (0.179 vs 0.184) (wave20/q58); the line-final -dy effect flipping sign between Currier A and B (2.186 vs 0.695) (wave2/e3-replication); the space layer being recovered better than in Latin or Italian (F1 0.776 vs 0.652) (wave21/q63).

## 6. What this project did NOT establish

Stated plainly, because the negatives are deliverables:

1. **No decipherment, no meaning, no identified language, cipher or generator.** Not one word of MS 408 has a verified meaning after this run.
2. **No hypothesis family established or refuted**, and no probability assigned to any. The statuses are qualitative.
3. **No mechanism reproduces K2 and K3 simultaneously.** The two unexplained anomalies have no candidate mechanism that produces both.
4. **No control corpus for constructed language, shorthand or glossolalia.** Those three rows rest on qualitative reasoning only.
5. **No matched medieval natural-language control for S_dep/F7.** The historical suite uses modern editions; verse and liturgical Latin were never run.
6. **No bounded-parameter meaningless generator matching the joint fingerprint.** Q58 proves this cannot be settled by text alone in principle.
7. **No proof that the manuscript is meaningful or meaningless.** Q58 shows "no message" is observationally compatible with any finite statistic battery; the reverse is equally true without a generator class.
8. **No reliable five-hand structure from text.** Only Currier A/B is recovered (ARI 0.857); the BIC-best k=6 solution is at the 47th percentile of a structureless null and tracks sections. This does not refute Davis's five hands; it says text statistics do not recover them (wave4/d4-scribes).
9. **No physical production findings.** Ink, pigment and retouching tests are at their sensitivity limit in the Yale scans; the pen/refill questions need a real bench (waves 5-6, 13-15).
10. **No label or diagram key, no word-object link, no word-colour or word-size link** (waves 1, 3, 4, 20, 21).
11. **No external witness, gloss, second copy or documented method.** The documentary record contains none; several questions close as "not decidable from text alone" for that reason (Q46, Q47, Q49, Q58, Q63, Q69).
12. **No validated solver.** C2 never cracked the Naibbe control (3.5% token accuracy vs 60% required); the word-level HMM estimator fails its known-answer controls; super-unicity is bounded only; resource scaling reaches at most 6.2% token accuracy (wave2/c2-solver; wave10/p-hmm-gain; wave12/p-super-unicity; wave21/q64).
13. **No independent evidence beyond three transcriptions of one manuscript.** ZL, IT and GC agree more than chance but share source and script; they are robustness checks, not independent samples.
14. **No physical page-order confirmation.** The Layfield-Davis reordering is not supported by our order-sensitive statistics (the statistics are order-invariant or the reordering effect is ~0.01-0.02 SD) (wave4/d3-page-order).
15. **No industry-standard caveat removal:** the "position NMI 6x natural language" figure must not be quoted without its line-model caveat (percentile 73-91 with source lines) (wave12/p-historical-nulls).

## 7. Decision rules for any future evidence

Updated pre-registered kill criteria, applied before new evidence is collected:

- **Natural language**: if a matched verse/liturgical Latin (or line-faithful medieval prose) control reaches S_dep >= 0.15 bits with F7b >= 0.020, strike the strongest contradiction; if all natural corpora stay <= 0.05, keep the family strained.
- **Verbose cipher**: if resegmentation or position-conditioned homophones reach F4 >= 0.10 and F7b >= 0.0113, the family survives; if every stream x segmentation cell stays below F4 0.08 and F7b 0.008, pure substitution is effectively excluded.
- **Hoax / generator**: if a <= 50-parameter meaningless generator reaches F4 >= 0.10 and F7b >= 0.0113 simultaneously, hoax survives; if it needs >= 200 parameters, it is strongly disfavoured.
- **Conlang / shorthand / glossolalia**: no verdict above Plausible is justified without a control corpus; with one, the family must land inside its band on h2, F4, F7b and G.
- **Any family** that cannot explain the paragraph-initial slot (OR 48.5), the section registers (K4) and the A/B modulation of S_dep (0.121 vs 0.241) is incomplete, whatever its other merits.
- **Any proposed reading** must first pass the Q69 gate: held-out pages, then variants, then passage grammar, then external confirmation - in that order, with decoy rejection and abstention (wave21/q69).

## 8. Provenance: what each wave contributed

All 21 waves are represented in this matrix. Folder names are abbreviated to the workstream level.

| Wave | Workstreams | Contribution to the matrix |
|---|---|---|
| 1 | A1 anchors, B1 corpus, B2 zodiac, C1 Naibbe, D1 imaging, E2 literature | Documentary chain; ZL/IT 47.5% agreement; zodiac has no cross-diagram key; verified Naibbe implementation (H1, length); imaging inventory; literature state |
| 2 | B6 line grammar, C2 solver, E1 bounds, E3 replication | Position grammar V 0.11 (5x generators); solver fails its Naibbe calibration; S_dep 0.180 vs Latin 0.032; -dy A/B reversal; A/B discriminant replicated |
| 3 | A2 Kircher, A3 marginalia, B3 labels, B5 sections, C4 battery, C5 Schwartz | Marginalia German/northern French; labels no key (R 55 vs 58.88); section registers (205); 10-feature battery (undecided, 6/10 outside control range); Schwartz procedure fails S_dep |
| 4 | A4 people, B4 label registers, B7 paragraphs, C6 robustness, D3 page order, D4 scribes | Paragraph-initial gallows OR 48.5; three strongest findings robust in ZL/IT/GC; order-sensitive stats unaffected ~0.01-0.02 SD by the proposed reordering; A/B recovered (ARI 0.857), five hands not |
| 5 | A5 archive packets, B8 neighbours, B9 chaining, C7 ciphers, D2 ink, D5 pen pilot | Word gain 0.046 = Naibbe, no lag-2, no formulas; no paragraph chain; 7 cipher/generator families none matching; no ink anomaly; pen pilot power analysis |
| 6 | B10 meter, D6 full-res, F0 matrix, X1-X3 ink identifiability | Prose-like, not metrical, line-final morphology V 0.34; full-res changes no ink verdict; F0 draft; refill invisibility and ink bound M <= (n+1)C |
| 7 | E4 decisive tests, G1 position, G2 suffix grammar, G3 positional null, P1 codex package | Test ranking and power; position explains none of S_dep (share 1.05); suffix grammar language-like; position-only generator produces zero MI |
| 8 | A6 other manuscript, D7 f116v, H1 line filling, H2 length, H3 GC, T audits | "Other Voynich" = Rohonc Codex; f116v cautious readings; packing explains ~0 of S_dep; length 14%; GC replicates G1/G3; S_dep survives four audits |
| 9 | Q1 open questions, Q2 issues | Full backlog inventory: 84 distinct open questions, 9 PRs; the map that later waves drained |
| 10 | P HMM gain, P MZ test, Q24 f56r, Q38 stable sign, Q41 rearrangement, Q57 multi-spelling | HMM glyph gain = Naibbe; I_MZ high but topic-model-explainable; stable sign identity high; free rearrangement negative; multi-spelling not excluded |
| 11 | P 17-signature, Q10 block regularity, Q11 inscriptions, Q27 candidate rows, TH80 pen threshold | Only 3/17 signatures discriminative; block regularity unit-dependent; inscriptions show no acrostic or label linkage; row selection unverifiable; 80% pen bar not achievable/calibrated |
| 12 | P historical nulls, P position-key retry, P super-unicity, Q17 optional substitution, Q22 repeated dose, Q65 palaeography | h2 lowest / MI highest / edge weakest of 12; position key negative; homophonic models intrinsically ambiguous; f/p do not expand as Davis proposed; 10.1% ZL/IT token disagreement mapped |
| 13 | Q13 contact indices, Q14 stacking marks, Q15 quire strokes, Q16 reclame pair, Q19 f115r, Q23 fragment table | Physical/archival questions mostly not closable from current images; f115r hand abstention stands; dictation-style recovery from fragment tables is non-invertible |
| 14 | Q05 ring order, Q28 anticipation, Q29 descenders, Q32 glyph spotting, Q48 f68r tables, Q51 spaces | No ring-order rule passes decoy rejection; anticipation bounded (k90 = 4 ZL); descender anchors partially valid; table/space questions bounded |
| 15 | Q01 quill trial, Q02 pause without ink, Q06 general requirement, Q07 contemporary witness, Q52 f106r initials, Q54 other word cuts | Bench requirements quantified for pen questions; decoy-freedom impossible for any finite statistic set; no contemporary witness in the record; the okain/akain contest remains image-bound |
| 16 | Q08 line-final power, Q09 restart criterion, Q12 reserved space, Q18 space above first line, Q20 circle presence | Line-final window underpowered; only held-out frozen predictions count as a restart; no tall-letter registration; the p f choice follows the previous paragraph's moving end (OR 3.6); circle-presence association closed non-selectively |
| 17 | Q21 zodiac numerals, Q25 figure vocabulary, Q26 designation pairs, Q30 assembly test, Q31 ee/dy, Q33 line-end reading | No numeral dose link; vocabulary not identifiable from label data; assembly detector only for same-topology moderate noise; the ee/dy association is real and form-specific; no sign-value rule can be built |
| 18 | Q34 inflections, Q35 stroke grouping, Q36 S127 family, Q37 known values, Q39 length vs repetition, Q40 marks | No independently verifiable inflection grouping; stroke grouping not decidable; within-word rearrangement refuted; ~half the alphabet must be known externally before verification works; Hebrew affinity length-dominated; mark mechanism negative |
| 19 | Q42 Hebrew entry, Q43 lengths-only, Q44 calendar, Q45 independent reading, Q46 restart conditions, Q47 restart audit | Hebrew 2016 entry is a one-letter correction; lengths-only leads cannot become readings; f103r calendar has a 1/19 power ceiling; restart conditions reduce to an external-information gate |
| 20 | Q49 reopening gate, Q50 okchdy, Q53 message-or-generator (Italian), Q56 free paths, Q58 content without order, Q59 colour/size | Reopening gate closed as a criterion; okchdy blocked; Italian matched control reaches 51.5% vs 80% power (not a model-size problem); written order wins over free paths; message-free generators match F4 but not F7; no colour/size link |
| 21 | Q60 labels, Q61 zodiac, Q62 fabrication, Q63 segmentation, Q64 resource scaling, Q69 decisive progress | No label-object link beyond style; zodiac clause A negative, stance data-blocked; no-message gesture chain does not converge; spaces well determined but signs/abbreviations not identifiable; resource scaling plateaus at 6.2% token accuracy; no rule family has produced a candidate reading |

## 9. Files

- `DECISION_MATRIX_FINAL.md` - this document (final matrix, constraints, surprising facts, non-findings, decision rules).
- `REPORT.md` - short summary with the French abstract.
- `data/digest_all.md`, `data/digest2.md`, `data/digest_selected.md`, `data/digest_outcomes.md` - extraction logs used to read all 116 reports compactly (not evidence themselves).

No new statistic was computed for F1. Every number above is quoted from a wave report; where two waves give slightly different values for the same quantity (different token filters or samples), both are cited or the more conservative one is used.
