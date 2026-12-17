# DECISION_MATRIX_FINAL.md - F1 decision matrix (final)

Project: Voynich assault (Beinecke MS 408). Date: 2026-12-17. Workstream F1.
Folder: synthesis/f1-matrix/. Owner: Matevž Gačnik. Executed by Brooster One + SubQ Savant 1.4 subagents.
**Supersedes** the draft `wave6/f0-matrix/DECISION_MATRIX.md` (wave 6, after 28 reports). This version synthesises the whole run: 116 distinct REPORT.md files across all 21 waves (120 files counting the three duplicate copies inside wave7/p1-codex-package).
No word of the manuscript has a verified meaning; every token is an unread form. This document assigns no meaning and offers no decipherment.

## 0. How to read this matrix

- **Status** is qualitative: Leading / Plausible / Strained / Disfavoured, with "(untested)" where no control corpus exists. It is **not** a probability. No family is established; no family is formally refuted.
- **Supporting** = evidence consistent with the family (not necessarily unique to it). **Contradicting** = evidence the family does not naturally explain. **Missing** = what the record does not contain. **Single test** = the observation that would most move the verdict, with its decision rule.
- Numbers are quoted from the wave reports, which contain their own limitations (no access to the originals; three transcriptions of one manuscript; control corpora that are often caricatures). Every item cites its wave folder.
- Robustness levels: **[H]** hard = replicated in at least two transcriptions, or proven order-invariant, or both; **[S]** soft = single transcription, single control, or model-dependent.
- Corpora named throughout: ZL (Zandbergen-Landini EVA), IT (Takahashi EVA-T), GC (v101), Latin (Caesar, Gutenberg #218), Italian (Manzoni, #45334), Naibbe ciphertext of the Latin, Timm/Schinner-style self-citation generator, Schwartz procedure.

## 1. What changed since the F0 draft

The F0 draft was built on waves 1-5. Since then, waves 7-21 ran 88 more reports. The changes that matter to the matrix:

| F0 open item | What later waves did | Result |
|---|---|---|
| "Audit the two anomalies" (E4 ranks T01, T02, T15 first) | wave8/t-audits | S_dep survives glyph-inventory, position, disagreement and register audits; it is modulated by register/section (A 0.121 vs B 0.241) |
| "Cheap robustness of position" | wave7/g1, wave8/h3 | Position is not the source of the dependence: share left after conditioning 0.95 (word), 1.05 (glyph); replicated on GC |
| "Natural-language band" | wave12/p-historical-nulls | 11 historical European texts, same size: the Voynich is the lowest of 12 on h2 and the highest of 12 on within-line MI |
| "Length / line packing as explanation" | wave8/h2, h1 | Length explains 14%; line packing explains 0.8-10% of the register and none of S_dep |
| "Strongest meaningless generator" | wave20/q58, wave21/q62 | A message-free word-bigram matches F4 (0.179 vs 0.184) but not F7 (0.0004 vs 0.0147); gesture chains on the no-message model do not converge |
| "Position-conditioned homophones / resegmentation" | not run | Still the top unexecuted cipher test |
| "Verse Latin control" | not run | Still missing; the historical suite uses prose/verse in modern editions |
| "Conlang, shorthand, glossolalia controls" | not run | Still no control corpus for any of the three |
| HMM, MZ, super-unicity, 17-signature, position-key | wave10, wave11, wave12 | HMM glyph-level gain matches Naibbe, not languages; I_MZ is high but a language-free topic model reaches 0.208; the Naibbe family is not super-unic; only 3/17 signatures are discriminative; position-key negative |
| Sign identity, multi-spelling, anagram, inflection | wave10/q38, q41, q57; wave18/q34 | Stable sign identity is high and lands in the plain-Hebrew range; key-free free rearrangement predicts nothing; multi-spelling is not excluded; no independently verifiable inflection grouping |

No number of the F0 draft was found to be wrong. Its qualitative summary ("six families, six statuses, none settled") stands; the effect sizes behind it are now larger, and two of its "most surprising" entries are replaced (section 5).

## 2. Summary

| Family | Status | Strongest pro | Strongest con |
|---|---|---|---|
| **Natural language** | **Strained** | Position grammar and section structure replicate in ZL/IT/GC (V 0.11; OR 48.5); stable sign identity sits in the plain-Hebrew band (Q38) | h2 2.207 is the lowest of 12 historical corpora and within-line MI 0.184 the highest; word-level gain 0.046 vs Latin 0.443, no lag-2 (B8, P-hist) |
| **Constructed language** | **Plausible (untested)** | Sharp position slots and section registers are what a design could produce (B6, B7, B5); no cipher/generator reproduces the profile (C7) | h2 far below any naturalistic phonology; word order information below every natural language tested (C4, B8); no conlang control ever run |
| **Verbose cipher** | **Strained** | Naibbe matches H1, h2, mean length, word gain and the glyph-level HMM gain almost exactly (C1, C4, B8, P-HMM) | No cipher reproduces position NMI (best 0.0019 vs 0.0226) or within-line S_dep (Naibbe 0.004 vs 0.180); substitution cannot create dependency (C7, E1) |
| **Hoax / meaningless** | **Strained** | No discourse structure, no formulaic pairs, no label key; message-free generators match all order-free statistics and F4 (B8, B9, B3, Q58) | S_dep ~30x generators, position grammar 5x, paragraph slot OR 48.5, section registers replicated, stable sign identity (E1, B6, B7, C6, Q38) |
| **Shorthand** | **Plausible (untested)** | Short words, low h2, strong line-final morphology fit an abbreviatory system (C4, B6, B10); spaces are well determined (Q63) | No shorthand corpus ever compared; A/B split and section registers would need two systems; Davis's expansions not supported (D4, B5, Q19) |
| **Glossolalia** | **Plausible (weak, untested)** | Low h2 and syllable repetition fit automatic production; no paragraph chain or formulas (C4, B8, B9) | 240 pages of stable section vocabulary and a robust A/B split are far more organised than typical samples (B5, D4); no corpus ever compared |

One-line reading: **the manuscript behaves like a verbose cipher at the character and word level (entropy, HMM gain, Markov gain) and like nothing on record at the boundary and position level (S_dep, F7, paragraph slot).** The second fact is what keeps every family alive.

## 3. Family by family

### 3.1 Natural language (plain, or lightly disguised by nulls/acrostics)

**Status: Strained.** Not refuted: several language-specific structures are real and replicated.

**Supporting evidence**
- Line position grammar is real and replicates: suffix x position Cramer V = 0.1127 (ZL), 0.1214 (IT), 0.1039 (GC mapped), about 5x the highest neutral generator (0.0224); NMI 0.0117-0.0134 (wave2/b6-line-grammar; wave4/c6-robustness).
- Paragraph-initial position is a sharp slot: 82.2% gallows-initial words vs 8.7% of continuation line starts, OR 48.5 [38.7-59.9], null mean 3.03; IT OR 45.9; paragraph-final slot also real (TVD 0.704 vs null 0.615, p 0.001) and initial/final vocabularies nearly disjoint (wave4/b7-paragraphs).
- Section vocabularies differ strongly and replicate: 205 ZL-significant word-section pairs; independently 183/734 significant in ZL, 189/705 in IT, 199/705 in GC native; Spearman 0.878-0.989 across sections; a page-order permutation never produces more than 16-33 against 183-199 observed (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B is a robust two-register split, as genre/hand/language mixtures produce: GMM k=2 ARI 0.857 vs Currier, split-half 0.896, cross-transcription 0.979; suffix discriminant accuracy 0.843, AUC 0.992 (wave4/d4-scribes; wave2/e3-replication).
- Stable sign identity: +0.396 (ZL), +0.401 (IT), +0.267 (GC) in EVA characters; +0.126/+0.108 in composed units, i.e. the plain unpointed-Hebrew range (+0.130/+0.125), above the text's own n-gram controls by +0.09 to +0.18 (wave10/q38-stable-sign).
- Suffix-class transition grammar is indistinguishable from Latin and Italian prose at matched size (the one measure that separates natural texts from the generator); ZL/IT joint matrices overlap 97.1% (wave7/g2-suffix-grammar).
- A held-out suffix-class grammar generalises to unseen pages about as well as for Latin and Italian: ZL +0.0394 bits/token vs Latin +0.0367, Italian +0.0351 (descriptive; the test is formally invalid by its own gates) (wave21/q69).
- Space layer behaves like a linguistic boundary layer: 93.4% of ZL boundaries confirmed by IT; space recovery F1 0.776 (ZL) and 0.752 (IT) vs Latin 0.652 and Italian 0.646 from each corpus's own lexicon; within-vs-across boundary entropy difference +0.931 bits, between Latin (+0.901) and Italian (+0.952) (wave21/q63).
- Paragraph length CV 0.745 sits between Caesar 0.438 and Augustine 0.797 (wave4/b7-paragraphs).

**Contradicting evidence**
- Character conditional entropy h2 = 2.225 (ZL) / 2.231 (IT) is far below prose (Latin 3.138, Italian 3.084), and **2.207 is the lowest of all 12 texts** in the historical suite (next lowest 2.830 Tucher; 0.62 bits below), across Latin, Italian, German and Czech (wave3/c4-battery; wave12/p-historical-nulls).
- Within-line boundary MI = 0.184 is the **highest of the same 12 texts** (historical max 0.141, Dante; Latin 0.018-0.048; 3.8-7.7x the Latin values): the text is far too locally dependent for prose, not too little (wave12/p-historical-nulls; wave2/e1-bounds).
- Word-level adjacent information is an order of magnitude below prose: Markov gain G = 0.046 bits (ZL), 0.032 (IT) vs Latin 0.443; lag-2 is absent (ZL -0.001, p 0.588) while Latin shows 0.056 (p 0.002); 0/65 top PMI pairs survive multiple testing vs 17/20 for Latin (wave5/b8-neighbors).
- No paragraph chaining: NMI excess 0.0047, p 0.230, vs Caesar 0.0206 (68% detection at this N) (wave5/b9-paragraph-chain; wave7/e4-decisive).
- Suffix classes capture more of the Markov gain than word identity (C = 2.66 ZL, 3.25 IT; Latin 0.71): the dependence is morphological-template-like, not lexical (wave5/b8-neighbors).
- The validated glyph-level HMM gain is cipher-like: +1.647 bits/letter vs Naibbe +1.699 and vs Latin +0.715 / Italian +0.720 (wave10/p-hmm-gain).
- I_MZ word clustering is above prose (ZL +0.257, IT +0.290 vs Latin +0.140, Italian +0.109) but **a language-free topic model reaches +0.208**: the metric measures lexical aggregation, not language (wave10/p-mz-test).
- Repetition-profile affinity with Hebrew is length-dominated and transcription-sensitive: Hebrew is rank 1 at character level but rank 36-39 when composite EVA units are merged, and several unrelated languages cluster as close (wave18/q39).
- Inflection-based readings are not independently verifiable: no grouping rule is specific, predictive and stable at once (stem2 is in-sample specific but fails held-out prediction p >= 0.71 and the frequency-stratified null p 0.085/0.68) (wave18/q34).

**Evidence still missing**
- A matched medieval natural-language control on S_dep and F7: the historical suite uses modern editions, and no verse/liturgical Latin has been run. E1's and E4's top language test is still open (wave2/e1-bounds; wave7/e4-decisive; wave12/p-historical-nulls).
- Language-appropriate position classes (EVA suffix classes degenerate for Latin) (wave3/c4-battery).
- A mechanism by which a natural language produces S_dep 0.18 and F7 0.022 while keeping normal word-level order.

**Single test that would most move the verdict**
Run the S_dep + F7b pipeline on matched-size verse Latin (hexameter) and on a line-faithful 15th-century manuscript corpus. Decision rule: if any natural corpus reaches S_dep >= 0.15 bits with F7b >= 0.020, the strongest contradiction is removed and the family moves up; if all stay <= 0.05, it stays Strained. Power is ample: the two-corpus MDE at 5,000 words is 0.006 bits (wave7/e4-decisive).

### 3.2 Constructed language (designed a priori or a posteriori)

**Status: Plausible (untested).** No conlang corpus has ever been run in this project.

**Supporting evidence**
- A designed system could produce the sharp position slots: line V 0.11 and paragraph-initial OR 48.5 (wave2/b6-line-grammar; wave4/b7-paragraphs).
- Section-specific vocabularies could be deliberate semantic organisation, replicated in three transcriptions (wave3/b5-sections; wave4/c6-robustness).
- Currier A/B could be two registers or two stages of one design, with ARI 0.857 (wave4/d4-scribes).
- No cipher or generator tested reproduces the profile, so some structured generative process remains; a conlang is one (wave5/c7-ciphers).
- Low h2 could come from a deliberately tiny phonotactic inventory (wave3/c4-battery).
- Stable sign identity (+0.126 in units, Hebrew-range) is what a designed sign system with consistent values would give (wave10/q38-stable-sign).
- Context interchangeability of near-variant pairs (0.050 ZL, 0.055 IT) is compatible with deliberate allography (wave10/q57-multi-spelling).

**Contradicting evidence**
- h2 2.22 is below every natural language measured (Latin 3.14; historical minimum 2.83): a conlang would need an unusually tiny repertoire (wave3/c4-battery; wave12/p-historical-nulls).
- Word-level order information is weaker than in every natural language tested (G 0.046 vs Latin 0.443), which a designed grammar with fixed order would not predict (wave5/b8-neighbors).
- No lag-2 and no paragraph chaining (wave5/b8-neighbors; wave5/b9-paragraph-chain).
- The A/B two-register split and six section registers would have to be maintained deliberately across 240 pages - possible, but a demanding design (wave4/d4-scribes; wave3/b5-sections).
- Contextual only: no 15th-century conlang tradition is documented, and the marginalia are ordinary German (f66r, f116v) and northern French (zodiac months, later hand) (wave3/a3-marginalia).

**Evidence still missing**
- Any constructed-language control in the battery.
- A morphology model: is the affix system small, closed and regular (designed) or messy (natural)? No MDL paradigm analysis has been run.

**Single test that would most move the verdict**
Add 2-3 conlang controls (Esperanto, Lojban, Quenya samples) to the C4/C7 battery and an MDL stem/affix segmentation measuring paradigm regularity. Decision rule: the family moves up if the Voynich falls inside the conlang band on h2, F4 and F7b while its morphology looks regular and closed; it moves down if conlangs stay far from it on h2 or G.
