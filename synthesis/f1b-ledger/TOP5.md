# TOP 5 new findings, ranked by evidential strength

Ranking rule (declared before ranking): each candidate was scored 0-2 on three criteria - (P) pre-registration of the design before results, (C) controls on material with a known answer, (R) replication of the main result in a second transcription or corpus. Ties are broken by the number of independent transcriptions/corpora, then by separation from the control. Scores are in the table; the paragraphs give the finding, the numbers, why it matters and what it does not prove.

| rank | finding | P | C | R | total |
|---|---|---|---|---|---|
| 1 | Within-line glyph dependency is far above every control | 2 | 2 | 2 | 6 |
| 2 | A genuine line-final register governed by position | 2 | 2 | 2 | 6 |
| 3 | A repeated sign keeps a consistent identity across words | 2 | 2 | 2 | 6 |
| 4 | The S127 anagram hypothesis is refuted without knowing the language | 2 | 2 | 2 | 6 |
| 5 | Section-specific vocabularies | 2 | 1 | 2 | 5 |

---

## 1. Within-line glyph dependency is far above every control

**Finding.** The mutual information between the last glyph of a word and the first glyph of the next word is about 0.18 bits in the Voynich text - an order of magnitude above natural languages and two orders above cipher or generator controls - and it survives every explanation attempted across 8 workstreams in 6 waves.

**Numbers.** ZL 0.1800 bits against Latin 0.0318 (5.7x), Naibbe ciphertext 0.0043 (42x) and a Timm/Schinner-style generator 0.0055 (33x) (wave2/e1-bounds). IT gives 0.1658 and GC (v101) 0.2063-0.2129 (wave4/c6-robustness; wave8/h3-gc). Conditioning on exact word length leaves 14.1% explained (0.1595 bits, threshold 0.02) (wave8/h2-length); a positional null that reproduces the real position grammar produces essentially zero MI, leaving a 0.1758-bit residual, 17x the equivalence margin (wave7/g3-positional-null); line-filling generators reach only 0.017-0.026 (wave8/h1-line-filling); alternative glyph inventories give 0.178-0.200 (0.071 for the stroke-minimal inventory that collapsed, wave8/t-audits); and 11 historical European texts span 0.018-0.141, placing the Voynich at percentile 100 (wave12/p-historical-nulls).

**Why it matters.** It is the single strongest quantitative anomaly of the manuscript: whatever generates the text must create dependency across word boundaries that no tested language, cipher or copying generator does, while the same statistic is normal in real prose.

**What it does not prove.** It does not identify the mechanism, a language, a cipher or a meaning. It is a property of glyph boundaries only (at word-identity level Latin is 2.5x the Voynich, wave7/g1-position-dependence), and it could still be produced by a generator not yet tested.

## 2. A genuine line-final register governed by position

**Finding.** Suffix classes are distributed very unevenly across positions in the line, far beyond any generator or shuffle control, and the effect is not explained by line filling.

**Numbers.** Cramer V = 0.1127 (NMI 0.0117) against a pre-registered floor of 0.10 and a best generator value of 0.0224 - 5x the highest control (wave2/b6-line-grammar); IT replicates at Spearman rho = 0.988. Across transcriptions: ZL 0.1130, IT 0.1217, GC mapped 0.1039 (wave4/c6-robustness). Packing generators reproduce only 0.0171-0.0260 (wave8/h1-line-filling). Outside paragraph-final lines the register still gives V = 0.244, with -am at OR 29.7 (wave17/q33). The intra-line seam MI is one of the few signatures that separates ZL (0.189) and IT (0.148) from four controls (0.006-0.064) (wave11/p-17-signature).

**Why it matters.** It means line ends are a real morphological slot, not an artefact of where words happen to fall - a structural fact that any account of the writing must reproduce.

**What it does not prove.** V is small in absolute terms (NMI 0.012): position explains about 1% of suffix uncertainty. It says nothing about what the suffixes mean; note that the Voynich position NMI (0.0142) is itself about 5x the Latin control's (0.0027) (wave3/c4-battery), so position structure is unusually strong, not merely present.

## 3. A repeated sign keeps a consistent identity across words

**Finding.** In words where exactly one sign repeats, that sign's identity is highly predictable from the rest of the word - far above Hebrew controls and n-gram baselines - and the result holds in all three editions.

**Numbers.** Cross-validated competence ZL +0.396, IT +0.401, GC +0.267; plain Hebrew (Torah, Kuzari) +0.130/+0.125, homophones +0.026-0.072, sign-permuted text about 0, Markov and random text negative; excess over the text's own n-gram models +0.094 to +0.177; in EVA units +0.126/+0.108, inside the plain-Hebrew range (wave10/q38-stable-sign).

**Why it matters.** It is direct evidence that a repeated sign behaves like one entity rather than a fresh symbol per occurrence - a necessary property of any systematic writing (but not a sufficient one).

**What it does not prove.** It establishes no sign value, key or meaning: a positional template generator fails everywhere, but a consistent identity could arise from word-formation rules alone. It says nothing about whether the symbols map to letters.

## 4. The S127 anagram hypothesis is refuted without knowing the language

**Finding.** The hypothesis that word order is kept while letters are scrambled inside each word (with twelve letters having two spellings) can be stated and tested without the language, and it is rejected for every known natural language control.

**Numbers.** An exact witness built to H passes calibration (C1 p = 0.35/0.84/0.72; anagram uniformity X2/df = 1.03), so the test is valid. The manuscript fails C1 (ZL h2 z = -603, position z = +26, boundary-dependence z = +130; IT and GC identical) and fails C2a: the bag-channel Markov gain is 0.038 bit (ZL) and 0.025 (IT) against 0.85 Hebrew, 0.44 Latin, 0.67 Italian. C2b is not rejected (z = 0.9) (wave18/q36).

**Why it matters.** It eliminates a specific published family of readings with a test that is calibrated on a known-answer witness and keeps its force across three editions - one of the cleanest hypothesis refutations in the project.

**What it does not prove.** It does not exclude all anagram variants (C3 needs an independently justified key) and does not establish any other hypothesis; it only removes one family for known natural languages.

## 5. Section-specific vocabularies

**Finding.** Words are strongly section-specific (herbal, astronomical, cosmological, biological, pharmaceutical, recipes), and the ZL findings carry over to the other transcriptions.

**Numbers.** In ZL, 834 word-section pairs tested, 205 significant at permutation p < 0.01 (1% expected under the page-shuffle null; observed share 12-38% per section) (wave3/b5-sections). 183 of 188 ZL-significant words replicate in IT at q < 0.05 with the same sign (wave3/b5-sections; PROGRESS.md). Cross-transcription robustness: 183 significant in ZL, 189 in IT and 199 in GC, with Spearman 0.878-0.989 against permutation maxima of 16-33 (wave4/c6-robustness).

**Why it matters.** It shows the manuscript has real, replicated register structure tied to sections - a fact any hypothesis must accommodate, and one that is stable across three independent transcriptions.

**What it does not prove.** It does not link sections to meanings or topics, does not tell whether the sections encode subject matter or style, and the control is a shuffle null only, not a known-answer corpus.

---

### Honourable mentions (just outside the top 5)

- **Davis expansions f = te, p = ke are not supported**: Delta_f = -0.647 [-0.738, -0.552] and Delta_p = -0.635 against natural positive controls +0.447/+0.459, calibrated power 1.0, IT replicates (wave13/q19-abstention-f115r).
- **The Schwartz 2026 writing procedure does not reproduce the anomaly**: S_dep -0.0030 (5 seeds) vs 0.1800, though S_edge mean 0.2452 passes (wave3/c5-schwartz).
- **The 80% pen-detector bar is not achievable or calibrated**: 75.77% reproduced exactly, best detector 76.39%, 278 hits short (wave11/th80-pen-threshold).
- **A refill is not identifiable in general from the deposited-volume profile**: 12/12 pre-registered predictions, indistinguishable to 1e-13 q0 (wave6/x1-refill-visibility); the ink bound M <= (n+1)C was re-derived and extended (wave6/x2-ink-bound).
- **Paragraph-initial words are 82.2% gallows-initial** (OR 48.5 [38.7-59.9]; IT 45.9) against a bootstrap null of 3.03 (wave4/b7-paragraphs).
