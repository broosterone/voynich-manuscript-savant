# Voynich Manuscript Assault - SubQ Savant

**Final report. A controlled, reproducible investigation of the Voynich manuscript (Beinecke MS 408).**

| Field | Value |
|---|---|
| Project lead | Matevž Gačnik |
| Executed by | Brooster One (OpenClaw harness) with SubQ Savant 1.4 |
| Model | subq/subq-savant-1.4 |
| Date | 2026-12-17 |
| Repository | voynich-manuscript-savant |
| This deliverable | synthesis/f2-report/REPORT.md |

**No decipherment is claimed.** No word of the manuscript has a verified meaning; every token treated below is an unread form. This report assigns meaning to nothing.

## Résumé (français)

**Résumé (français).** Ce rapport final décrit l'attaque contrôlée du manuscrit de Voynich (Beinecke MS 408), menée en 23 vagues et 127 workstreams distincts par Brooster One (harnais OpenClaw) avec SubQ Savant 1.4, sous la direction de Matevž Gačnik. Aucun mot du manuscrit n'a reçu de signification vérifiée : aucun déchiffrement n'est revendiqué. Chaque test a été pré-enregistré, calibré sur du matériel à réponse connue et, quand possible, répliqué sur les trois transcriptions ZL, IT et GC. Cinq résultats ressortent : la dépendance de frontière intra-ligne (0,180 bit contre 0,032 pour le latin), le registre morphologique de fin de ligne (V = 0,1127 contre 0,0224 pour le meilleur générateur), l'identité stable des signes répétés (+0,396 contre +0,130 en hébreu), la réfutation de l'hypothèse d'anagramme S127 et la structure lexicale par section (183/188 mots répliqués en IT). Aucune des six familles d'hypothèses (langue naturelle, chiffre verbose, canular, langue construite, sténographie, glossolalie) n'est établie ni réfutée ; 22 contraintes K1-K22 encadrent toute hypothèse future. Le rapport documente aussi l'usage (modèle, taux de cache de 93 % à la première mesure) et les limites : trois transcriptions d'un même manuscrit, aucun témoin externe, compteurs de jetons par exécution et nombre de compactions non exposés par le runtime.

## 1. Executive summary

### 1.1 What was attempted

A full assault on the Voynich manuscript along five planned tracks (A history and provenance, B text-internal evidence, C computational inversion, D materials and making, E meta and bounds), plus a systematic drain of the 84 open questions of a parallel public research repository (the Codex backlog, Q01-Q69) and, after the first synthesis, a six-part mechanism hunt (M1-M6).

- 23 waves, 127 unique workstream reports (130 REPORT.md files counting three duplicate copies inside wave7/p1-codex-package), each in its own folder following the standard layout (PRE-REGISTRATION.md, REPORT.md, src/, data/).
- All subagents ran on subq/subq-savant-1.4 under the OpenClaw harness; every workstream was confined to its own folder and none modified shared inputs or sent messages.
- Every test was pre-registered (thresholds, kill criteria and decision rules written before looking at results), calibrated on material with a known answer, and where possible replicated on a second or third transcription.
- Three transcriptions of the manuscript were used throughout: ZL (Zandbergen-Landini, EVA-), IT (Takahashi, EVA-T) and GC (v101, EVA-G). Control corpora included Caesar's Latin and Manzoni's Italian (both from Project Gutenberg), 11 historical European texts, a verified Naibbe verbose cipher, a Timm/Schinner-style self-citation generator and the Schwartz writing procedure.

### 1.2 What was achieved

- A documented evidence base of 123 reports, a final decision matrix (synthesis/f1-matrix/DECISION_MATRIX_FINAL.md) and a contribution ledger (synthesis/f1b-ledger) with one comparable row per workstream.
- Six hypothesis families assessed against the whole record: natural language, verbose cipher and hoax/meaningless writing are **Strained**; constructed language, shorthand and glossolalia are **Plausible (untested)** because no control corpus for them has ever been run. **No family is established and none is formally refuted** (F1).
- A constraint set of 22 hard or soft constraints (K1-K22) that any future hypothesis must satisfy, with effect sizes (section 4).
- Five new findings ranked by a pre-declared rule (pre-registration, known-answer controls, replication): within-line glyph dependency, the line-final register, stable sign identity, the refutation of the S127 anagram family and section-specific vocabularies (section 1.3).
- All 84 Codex open questions addressed at least once (closed, bounded, or documented as not closable from text alone); the backlog is drained.
- No decipherment, no meaning, no identified language, cipher or generator. This is stated as a result, not a failure: negative results were deliverables by design.

### 1.3 Top 5 new findings

Ranking rule (declared before ranking): each candidate scored 0-2 on pre-registration (P), known-answer controls (C) and replication (R); ties broken by number of independent editions, then separation from the control. Full text in synthesis/f1b-ledger/TOP5.md.

| Rank | Finding | P | C | R | Total |
|---|---|---|---|---|---|
| 1 | Within-line glyph dependency far above every control | 2 | 2 | 2 | 6 |
| 2 | A genuine line-final register governed by position | 2 | 2 | 2 | 6 |
| 3 | A repeated sign keeps a consistent identity across words | 2 | 2 | 2 | 6 |
| 4 | The S127 anagram hypothesis refuted without knowing the language | 2 | 2 | 2 | 6 |
| 5 | Section-specific vocabularies | 2 | 1 | 2 | 5 |

1. **Within-line glyph dependency.** MI between the last glyph of a word and the first glyph of the next is 0.1800 bits (ZL), against Latin 0.0318 (5.7x), Naibbe ciphertext 0.0043 (42x) and a Timm-style generator 0.0055 (33x) (wave2/e1-bounds). IT gives 0.1658 and GC 0.2063-0.2129 (wave4/c6-robustness; wave8/h3-gc). It survives conditioning on position (share 1.05, wave7/g1), exact length (14.1% explained, wave8/h2), line packing (wave8/h1), alternative glyph inventories (0.178-0.200; wave8/t-audits) and 11 historical European texts (0.018-0.141, Voynich at percentile 100; wave12/p-historical-nulls). It identifies no mechanism, language or meaning.
2. **Line-final register.** Suffix classes are distributed unevenly across line positions, far beyond generators: Cramér V = 0.1127 (NMI 0.0117) against a pre-registered floor of 0.10 and a best generator value of 0.0224, 5x the highest control (wave2/b6-line-grammar); IT replicates at Spearman rho 0.988; GC mapped gives 0.1039 (wave4/c6-robustness). Outside paragraph-final lines V is still 0.244, with -am at OR 29.7 (wave17/q33). Position explains about 1% of suffix uncertainty; it says nothing about meaning.
3. **Stable sign identity.** In words where exactly one sign repeats, its identity is predictable far above controls: cross-validated competence +0.396 (ZL), +0.401 (IT), +0.267 (GC); plain Hebrew +0.130/+0.125; homophones +0.026 to +0.072; sign-permuted text about 0; excess over the text's own n-gram models +0.094 to +0.177; in EVA units +0.126/+0.108, inside the plain-Hebrew range (wave10/q38-stable-sign). A systematic identity is necessary for any writing, but no sign value or key follows.
4. **S127 anagram family refuted.** The hypothesis that letter order inside words is destroyed while word order is kept can be stated and tested without the language. An exact witness built to it passes calibration (C1 p = 0.35/0.84/0.72; anagram uniformity X2/df = 1.03), while the manuscript fails C1 (h2 z = -603, position z = +26, boundary z = +130; identical in IT and GC) and fails C2a: bag-channel Markov gain 0.038 bit (ZL) and 0.025 (IT) against 0.85 Hebrew, 0.44 Latin, 0.67 Italian (wave18/q36). It removes one published family for known natural languages; it does not exclude all anagram variants.
5. **Section vocabularies.** In ZL, 834 word-section pairs were tested and 205 are significant at permutation p < 0.01 (1% expected; 12-38% observed per section) (wave3/b5-sections); 183 of 188 ZL-significant words replicate in IT with the same sign (q < 0.05); across transcriptions 183 (ZL), 189 (IT) and 199 (GC) words are significant, with Spearman 0.878-0.989 against permutation maxima of 16-33 (wave4/c6-robustness). It proves replicated register structure, not meaning, topic or subject matter.

### 1.4 One-paragraph reading

The manuscript behaves like a verbose cipher at the character and word level (entropy, HMM gain, Markov gain) and like nothing on record at the boundary and position level (S_dep, position NMI, paragraph slot). The second fact is what keeps every family alive, and the first is what makes the cipher family the closest surface match.

## 2. Method

### 2.1 Pre-registration discipline

Every workstream wrote a PRE-REGISTRATION.md before computing its target statistic, fixing the estimator, the corpora, the controls, the decision thresholds and the kill criteria. Amendments were written and hashed before the run they concerned (example: wave22/m1, three amendments, hashes in data/prereg_hash.txt). Of the 117 workstreams covered by the F1b ledger, 112 are pre-registered (95.7%): 107 with a dedicated file and 5 with an in-report pre-registered design (a1, b1, c1, d1, e4); the 5 without are e2-lit, a5, f0-matrix, q1 and q2. Workstreams that failed a gate were retried under the same rule or closed (C3 never ran because C2 failed its Naibbe calibration: 3.5% held-out token accuracy against a required 60%).

### 2.2 Transcriptions and corpora

- **ZL**: Zandbergen-Landini EVA- (ZL3b-n.txt), the primary transcription.
- **IT**: Takahashi EVA-T (IT2a-n.txt), independent transcription used for replication.
- **GC**: EVA-G v101 (GC2a-n.txt), third transcription used for robustness.
- The three agree far more than chance (47.5% exact token agreement on 5,214 paired lines against 2.05% permuted, z about 292; wave1/b1-corpus) but are three readings of one manuscript, not independent samples. ZL/IT differ on 10.1% of aligned tokens (89.9% identical; wave12/q65).
- **Controls**: Latin (Caesar, Gutenberg #218) and Italian (Manzoni, #45334) prose; 11 historical European texts (Latin, Italian, German, Czech); Naibbe verbose homophonic cipher of the Latin, verified against the reference decoder (wave1/c1-naibbe); Timm/Schinner-style self-citation generator; Schwartz procedure; shuffled-Voynich and unigram nulls.

### 2.3 Controls

The F1b classification records, for the 117 ledger workstreams: 76 with known-answer positive controls, 21 with control corpora only, 9 with null-only controls, 8 with none and 3 with source verification only. A test was required to first run on material with a known answer (real language, real cipher, known generator). Where a control itself failed (e.g. the word-level HMM estimator on its known-answer controls, wave10/p-hmm-gain; the HMM segmenter on its positive control, wave15/q54), the result was reported as descriptive or invalid, not as evidence.

### 2.4 Replication and robustness

Replication in a second transcription or corpus applies to 64 workstreams: 38 replicate, 23 partially, 3 not at all (b2-zodiac, b9-paragraph-chain, q14-stacking-marks). Every F1 constraint is marked [H] hard (replicated in at least two transcriptions, or proven order-invariant, or both) or [S] soft (single transcription, single control or model-dependent). The three flagship text findings were rerun on ZL, IT and GC (wave4/c6-robustness), and the S_dep anomaly was separately audited against glyph inventory, position, length, line packing, and ZL/IT disagreement (wave8/t-audits).

### 2.5 Decision rules and bookkeeping

PLAN.md fixed the 48-hour horizon, the folder isolation rule (one workstream per folder, no messages, no shared-input edits) and the kill criteria. STATE.md drove the queue: the first todo whose dependencies are done, 2-hour staleness retry, and C3 only if C2 cracks its control. PROGRESS.md logs every wave; USAGE.md logs model and agent calls per wave; each wave is a git commit. From 2026-12-18 06:00 the queue switches to synthesis, PDF and packaging only.

## 3. Contributions by track

This section lists every workstream with its headline number and, where the source report states one, a comparable gain index next to its own control. The rows for waves 1-21 come from synthesis/f1b-ledger/data/contributions.csv (117 rows); wave 22 (M1-M6) was committed after the ledger and is added here from its own reports. Gain indexes are heterogeneous by design (bits, odds ratios, Cramér V, percent accuracy, z): no cross-workstream composite exists, and none was invented. Every number is quoted from the cited wave report, which carries its own limitations.

### 3.0 Wave overview

| Wave | Workstreams | Wave | Workstreams |
|---|---|---|---|
| 1 | A1 B1 B2 C1 D1 E2 | 12 | P-HIST P-POSKEY P-SUPERUNI Q17 Q22 Q65 |
| 2 | B6 C2 E1 E3 | 13 | Q13 Q14 Q15 Q16 Q19 Q23 |
| 3 | A2 A3 B3 B5 C4 C5 | 14 | Q05 Q28 Q29 Q32 Q48 Q51 |
| 4 | A4 B4 B7 C6 D3 D4 | 15 | Q01 Q02 Q06 Q07 Q52 Q54 |
| 5 | A5 B8 B9 C7 D2 D5 | 16 | Q08 Q09 Q12 Q18 Q20 (Q21 failed) |
| 6 | B10 D6 F0 X1 X2 X3 | 17 | Q21 Q25 Q26 Q30 Q31 Q33 |
| 7 | E4 G1 G2 G3 P1 (D7 retried) | 18 | Q34 Q35 Q36 Q37 Q39 Q40 |
| 8 | T D7 H1 H2 H3 A6 | 19 | Q42 Q43 Q44 Q45 Q46 Q47 |
| 9 | Q1 Q2 | 20 | Q49 Q50 Q53 Q56 Q58 Q59 |
| 10 | P-HMM P-MZ Q24 Q38 Q41 Q57 | 21 | Q60 Q61 Q62 Q63 Q64 Q69 |
| 11 | P-17SIG Q10 Q11 Q27 TH80 (poskey retried) | 22 | M1 M2 M3 M4 M5 M6 |

### 3.1 Track A - History and provenance (6 workstreams)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| A1 (w1) | Documentary chain of the manuscript | 3 of 8 hand-offs directly documented | Widemann price-match control: 1 of 126 Rudolf II transactions |
| A2 (w3) | Where are the Voynich-related Kircher/Baresch/Marci letters? | 11 documented surviving pieces (9 in APUG); 5 of 6 digitisation targets archived, 354r missing | non-Voynich catalogue entry checked in the same film inventory |
| A3 (w3) | What do the marginalia imply (f66r note, month names, f116v)? | month-name distance closest to northern-French forms; f66r note German (only 'der' secure) | negative control 'zwickelbromm' absent; positive Latin month names; edit-distance control |
| A4 (w4) | Who were the people, and what archives hold their papers? | 25 archive pointers: 5 direct (D), 16 archival (A), 3 A/S, 1 secondary (S) | negative controls on domain names; expected-empty NKP author search |
| A5 (w5) | What archive requests should be sent, and are the packets correct? | 39 validation checks, 0 failures (PASS); MSI covers 10/213 canvases (4.7%), 203 without | independent check register (V1-V4) |
| A6 (w8) | Is 'the other Voynich manuscript' the Rohonc Codex? | Yes - Rohonc Codex (Hungarian Academy, K 114) | CONFIRMED vs REPORTED grading fixed before the search |

Gain index: A1 is the only workstream with a quantified documentary gain (1 of 126 transactions for the Widemann link); the others are inventories graded D/A/S.

### 3.2 Track B - Text-internal evidence (10 workstreams)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| B1 (w1) | How far do ZL and IT agree? | 47.5% exact token-list agreement (5,214 paired lines) | permuted 2.05% +/- 0.16% (min 1.7, max 2.4): z about 292, about 23x |
| B2 (w1) | Are zodiac month names encoded, and do tokens recur across diagrams? | 0 of 10 month names among EVA tokens (3 only in ZL editorial comments; 0 in IT) | 10,000-permutation nulls, seed 20261216 |
| B3 (w3) | Do repeated labels recur above chance? | Not above chance (the pre-registered answer was No); R = 55 vs null 58.88, p = 0.9993 | token-shuffle null, 10,000 permutations |
| B4 (w4) | Do same-section label registers share tokens above chance? | No: ZL 4 vs null mean 13.62 [9, 18] (p = 0.0001); IT 7 vs 12.51 [8, 17] (p = 0.0092) | label-shuffle null; known-answer self-tests: far BELOW chance |
| B5 (w3) | Which words are section-specific? | 205 ZL-significant word-section pairs; 183/188 replicate in IT (q < 0.05, same sign) | page-shuffle null: 1% expected at p < 0.01 vs 12-38% observed |
| B6 (w2) | Are there position classes in lines (suffix x position)? | Cramér V = 0.1127 (NMI 0.0117, N = 33,243) | pre-registered floor 0.10; best generator 0.0224: 5.0x |
| B7 (w4) | Are paragraph-initial words special? | 82.2% gallows-initial vs 8.7% of continuation line starts (608/740) | bootstrap null OR mean 3.03 (q95 3.32): OR 48.5 [38.7-59.9]; IT 45.9 [36.9-58.1] |
| B8 (w5) | Is adjacent-word dependence class-driven and local, or formulaic? | cross-validated suffix-class gain G = 0.046 bits (ZL), 0.032 (IT) | Latin 0.443; Timm 0.148; Naibbe 0.046; shuffled 0.000; C = 2.66 (ZL)/3.25 (IT) = class-driven |
| B9 (w5) | Does a paragraph's initial word depend on the previous paragraph's final word? | NMI excess +0.0047 (p = 0.230; all Holm p = 1.0); M_letter +0.0125 bits | Latin control DOES detect chaining; 95th pct null 0.1499 vs obs 0.1375; threshold 0.02 missed 4x |
| B10 (w6) | Are Voynich lines metrical? | CV of syllables per line 0.410 (ZL), 0.408 (IT) | hexameter 0.080; fixed-width prose 0.088; ragged prose 0.384: about 5x more variable than hexameter, no excess regularity |

Line-final morphology in B10 is a strong slot: last-two-character V = 0.341 (prose 0.045, hexameter 0.209; N_eff 17.6 vs 4.7).

### 3.3 Track C - Computational inversion, mechanism probes and post-synthesis mechanism hunt

#### 3.3.1 Planned inversion C1-C7 (6 workstreams; C3 did not run)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| C1 (w1) | Can the Naibbe verbose cipher be implemented and verified? | 305/305 lines recovered, 0 failed tokens | reference decoder byte-identical (Gallic + own ciphertext); published Pliny ciphertext 86.5% lines; |H1(mine) - H1(Greshko)| = 0.0024 bit; |H1 - Voynich| = 0.0108 |
| C2 (w2) | Does the solver crack the Naibbe Latin control before touching the Voynich? | held-out token accuracy 0.035 (char 0.228) vs required 0.60 (0.80) | random mapping 0.014/0.123; marginal-frequency 0.021; NOT VALIDATED, so the C3 gate stayed closed |
| C4 (w3) | Which hypothesis class does the 10-feature profile favour? | undecided (nearest-profile margin 0.47; outside the control range on 6/10 features) | Latin, Italian, Naibbe, Timm and shuffled-Voynich profiles |
| C5 (w3) | Does the Schwartz 2026 writing procedure reproduce the residual anomalies? | S_dep generator mean -0.0030 (5 seeds) vs ZL 0.1800 | calibrated on TTR (4.8856 vs 4.7865) and length (4.4799 vs 4.4788); Latin, Timm, shuffle controls; NOT reproduced (5/5 seeds < 0.05); S_edge 0.2452 vs 0.2400 passes but only 2/5 seeds |
| C6 (w4) | Do the three strongest text findings survive other transcriptions and page orders? | F1 line-end V 0.1130 -> 0.1217 (IT) -> 0.1039 (GC); F2 0.1805 -> 0.1657 -> 0.2063 bits; F3 183 -> 189 -> 199 significant | within-line shuffle max about 0.02; Latin prose control reproduced to the third decimal; 3/3 robust |
| C7 (w5) | Which cipher/generator family reproduces the anomaly profile? | position NMI: ZL 0.0226, IT 0.0243; best family Naibbe 0.0019; Latin control 0.0012 | Latin, homophonic, nomenclator, Vigenère, transposition, Naibbe, Timm, Rugg; 12x below ZL; no family reaches 3/4 criteria |

C3 (Voynich solver run) is recorded as not applicable: C2 never cracked the Naibbe control.

#### 3.3.2 Mechanism probes G, H, T, TH80 and P (waves 7-12)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| G1 (w7) | Is within-line word dependence mediated by position in the line? | share of delta-MI remaining after conditioning: ZL 0.95 (5% explained); IT 1.16; glyph S_dep 0.1857 vs 0.1800 | Latin share 0.69 (31% explained); Naibbe 0.83; Timm 1.03 |
| G2 (w7) | Does the suffix-class transition matrix look like a natural language? | diagonal share 0.178 vs 0.118 expected (ratio 1.50) | SHUF_V 1.38; LATIN 1.07; ITALIAN 0.98; NAIBBE 0.97, so the diagonal excess is not language-like; but symmetry excess ZL +0.023 (p 0.002) groups it with Latin +0.027 and Italian +0.033 and away from Timm -0.006 (p 0.192) and shuffle +0.002; second-order gain G2_cv -0.063 vs shuffle -0.071 (p 0.059, ZL) |
| G3 (w7) | Do position effects alone explain the within-line MI? | residual 0.1758 bits (observed 0.1728 - POS mean -0.0030) | POS null reproduces position NMI 0.0106 vs 0.0102 observed; 17x the 0.01-bit equivalence margin; refuted in ZL, replicated in IT and Latin |
| H1 (w8) | Does line-filling mechanics explain the line-final register? | ZL V 0.1127; packing generators LF-CUT 0.0171, LF-OVER 0.0260, LF-LEN 0.0172 | UNI 0.0164 at the analytic floor; positive control SYN-LINK S_dep 0.894 bits [0.878-0.905]; generators 4-7x below |
| H2 (w8) | Is the 0.18-bit anomaly a length artefact? | share of delta-MI explained by exact length: 14.1% (ZL; delta_CMI 0.1595, r = 0.859), 11.3% (IT) | threshold delta_CMI <= 0.02 and share >= 0.80 far from met: NOT length-mediated; Latin and Italian r > 1 (suppressor) |
| H3 (w8) | Do G1 and G3 replicate on GC (v101)? | position share GCm 0.969 / GCn 0.857; G3 residual 0.1907 / 0.1973 bits | pipeline reproduces ZL numbers to the last digit (0.1162, 0.1728) |
| T (w8) | Are the S_dep findings artefacts of glyph inventory or transcription? | ZL 0.184 (EVA-greedy), 0.178 (no digraphs), 0.200 (v101), 0.071 (stroke-minimal); IT 0.169/0.163/0.061 | SYN-COPY positive 0.480; SYN-IND negative about 0.000; survives all audits except the collapsed stroke-minimal inventory |
| TH80 (w11) | Can study 161's 80% pen-detector bar be beaten, and is it calibrated? | best detector 76.39% (derivative) vs 75.77% reproduced; 80% needs 6,161 hits, 278 missing | 5 pre-registered detectors; power at 5% false alarms 5-9%; realistic noise recovery 40.3%; 80% judged neither achievable nor calibrated |
| P-HMM (w10) | Does the held-out HMM gain look like a natural language? | glyph level: Voynich about Naibbe, far above Latin, Italian and Timm | word-level estimator FAILED its known-answer controls (descriptive only); 39% of ZL word-level gain survives within-line shuffle |
| P-MZ (w10) | Does Montemurro-Zanette I_MZ separate the Voynich from languages? | ZL +0.257; IT +0.290 | Latin +0.140; Italian +0.109; Macer +0.054; Naibbe -0.032; shuffled 0 (p 0.005); a language-free topic model reaches 0.208, so it is not a language measure |
| P-17SIG (w11) | Does the 17-signature bench discriminate? | 1 of 17 signatures robustly discriminative (intra-line seam MI): ZL 0.189, IT 0.148 | 4 controls 0.006-0.064; Timm dominates repetition signatures (154.5); ZL passes 9/17, IT 12/17 |
| P-HIST (w12) | Where does the Voynich sit among historical European texts on six statistics? | h2 2.207 (percentile 0; historical 2.830-3.286); within-line MI 0.184 (percentile 100; 0.018-0.141); position NMI 0.040 (percentile 100; 0.003-0.007); hapax percentile 91; edge coupling 0.249 (percentile 0; 0.513-1.263) | 11 texts of 34,863 words each (Latin, Italian, German, Czech); 3 of 6 statistics outside the historical range |
| P-POSKEY (w12) | Is a position-dependent cipher key recoverable from ciphertext alone? | G = 34.87 bits vs null median 58.58 (p = 0.851); held-out gain -1.18e-4 bit/letter | synthetic control: 11/11 positions recovered exactly for 3 keys (min margin 195.7 bits); NEGATIVE |
| P-SUPERUNI (w12) | Is the Naibbe ciphertext super-unique at practical window sizes? | 0% unique windows at w = 6 (predicted >= 90%) -> FAIL; model-level L* = 2 as predicted | 6 calibration codes with known answers (5/6 match; C2 had a pre-registration arithmetic error) |

#### 3.3.3 Mechanism hunt M1-M6 (wave 22, after the F1/F1b synthesis)

| ID | Question | Headline result | Control / gain index |
|---|---|---|---|
| M1 | Can boundary shape merging (sandhi, ligature) produce S_dep? | mergeable pairs carry a NEGATIVE share (ZL -8.2%, IT -6.6%); (y,q) alone carries 38.8%; the non-identical core S is not detectable (p 0.30, 5 events); merging ALL M2 boundaries reconstructs at most 0.065 bit | reproduces E1 exactly (0.1800/0.1657/0.0319); parser = B1 (0 mismatches in 5,385/5,215 loci); family-injection control 0.769 (threshold 0.80, narrow miss) |
| M2 | Can a slot-template grammar (onset + stem + suffix) reproduce S_dep? | TPL-MARG -0.0000 +/- 0.0006 bit (target 0.180 +/- 0.02) -> NOT a mechanism; TPL-POS reproduces position NMI (0.0097 vs 0.0107) but S_dep -0.0027 | UNI zero control -0.0021; TPL-CHAIN reaches 0.1890 +/- 0.0035 only as an observed 476-state transition ceiling; whole-word COPY positive control failed (-0.0014), post-hoc edge-coupling injection succeeded (0.2876) |
| M3 | Can a position-state Markov generator close the S_dep gap? | no: S5 delta -0.0027 [-0.0048, -0.0005] vs observed 0.1727; the family is bounded at 0.016 bit by a data-processing argument | reproduces position NMI 0.0102 observed vs 0.0099-0.0104 generated; word-level Markov control recovers +0.1073 bit; KAT-1 -0.0029 [-0.0050, -0.0011] and KAT-2 0.1727 vs 0.1728 +/- 0.005 pass |
| M4 | Can documented medieval Latin abbreviation raise S_dep from Latin 0.032 to 0.180? | no: Caesar 0.0319 -> 0.0220; Augustine 0.0276 -> 0.0214; marks-kept variant max 0.041 (Caesar) / 0.029 (Augustine) | matched random truncation 0.007-0.014; within-line shuffle about 0; M6 records the later cross-family audit as incomplete for M4 (rc=137 runs) |
| M5 | Can a context-dependent cipher manufacture S_dep, and at what key cost? | yes: BCH reaches S_dep 0.18 with a 29-glyph key (0.50 bit at 46); simple homophonic never exceeds 0.034 whatever the key, bounded by the Latin plaintext 0.032 | at the calibration point h2 3.10 vs Voynich 2.22 and position NMI 0.003 vs 0.023: the joint profile, not S_dep alone, constrains; identity substitution reproduces Latin 0.0319 |
| M6 | Which mechanism family wins on MDL grounds? | no eligible MDL winner: no family reproduces the joint profile (F4 >= 0.10, F7b >= 0.0113, h2 <= 2.60, |F5| <= 0.081, S_dep 0.180 +/- 0.02) | BCH is the least-cost S_dep-only candidate (28-29 key entries) but fails h2 and F7b at K = 29; TPL-CHAIN is the only validated scalar-window match but is a same-data ceiling with a 476-state table |

The M workstreams test mechanisms, not readings: none assigns a meaning, and M5 shows explicitly that S_dep alone cannot distinguish language from cipher, which is why the joint profile is the operative criterion.

### 3.4 Track D - Materials and making (7 workstreams)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| D1 (w1) | What imaging material exists for MS 408? | Yale IIIF inventory: 213 canvases, about 2.51 GP; multispectral inventory 45.16 GB | pre-registered 100 MB download threshold: nothing downloaded |
| D2 (w5) | Are ink/pigment anomalies visible in the Yale scans? | 17 stage-1 outlier calls, 15 retracted; the 40v retouch hit is not trusted (positive control missed) | repeat-derivative noise floor; synthetic retouch positive control; paper-region negative control |
| D3 (w4) | Does the Layfield-Davis page order change order-dependent measurements? | support criterion S2 below q95 -> NOT supported | arbitrary page-order permutations; effect < 1 bound SD |
| D4 (w4) | Do text features recover the scribal hands? | GMM k=2 ARI 0.857 vs Currier A/B; k=6 ARI 0.294; split-half 0.441 (< 0.50) | permutation null 1,000; token-resampling null; cross-transcription ARI 0.979 (k=2); five hands NOT recovered |
| D5 (w5) | Can a calligrapher pilot detect quill refill points, and is study 161's fade rule sound? | rank-1 boundary hit rate R1 0.72 vs R2 0.58 at sigma 0.05, J = 0.20 (chance 0.14) | real-page noise bound sigma; pre-controls C0-C4; E1 threshold 20/72: exact type-I 0.0021, power 0.7 |
| D6 (w6) | Do the D2 ink verdicts survive full resolution? | median |z| <= 0.14 (12 pages); no D2 verdict changes | byte-identical refetch; codec noise floor; 2 synthetic retouches at full res, neither flagged |
| D7 (w8) | What do published readings of f116v Latin-script words support? | 2 Voynich tokens (oror, sheey) vs 23 Latin tokens; 25 reading rows from 3 sources | positive anchors oror/sheey match; negative control 'zwickelbromm' matches no reading |

### 3.5 Track E - Meta and bounds (4 workstreams)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| E1 (w2) | What is detectable at 38k words, and how anomalous is within-line dependency? | S_dep 0.180 bits (ZL) | Latin 0.032; Naibbe 0.0043; Timm 0.0055; MDE 0.005 at 85-89% power: 5.7x Latin, 42x Naibbe, 33x Timm |
| E2 (w1) | What does the 2024-2026 literature claim, and what has been replicated? | 14 peer-reviewed works + 27 preprints + 3 GitHub + 7 press clusters; 0 full replications, 1 partial, 1 underlying observation | nonsense query returned 0/20 Voynich-titled records |
| E3 (w2) | Do three published repo findings replicate? | line-final -dy OR 0.838 (ZL, p 1.3e-4), depleted, the opposite of the claim; Currier A 2.186 vs B 0.695 | within-line permutation null median OR 0.939 (q99.9 1.068); fixed-suffix -am control OR 23.5; neighbour MI and the A/B split replicated, the -dy statement did not |
| E4 (w7) | What would change our mind, and what can the manuscript size resolve? | S_dep ZL-Latin gap about 250 SD (overpowered); F7b 0.0264 +/- 0.0011; h2 2.194 +/- 0.0067 | two-corpus MDE at 5,000 words 0.0060 bits; paragraph chaining needs NMI 0.0235 for 80% power at N = 533 (Caesar 0.0206 at 68%) |

### 3.6 Track X - Codex-harness extensions (4 workstreams)

| ID (wave) | Question | Headline result | Control / gain index |
|---|---|---|---|
| X1 (w6) | Is a quill refill always visible from the ink-volume profile? | NOT identifiable in general: 12/12 pre-registered predictions pass | identical histories give zero difference; volume balance 2e-15 C; indistinguishable to 1e-13 q0 vs pre-registered 1e-9 |
| X2 (w6) | Does the ink bound M <= (n+1)C replicate independently? | 7,500 (M, C) pairs checked against exhaustive DP, 0 divergences; published 1,455 couples / 465 windows reproduced exactly | exact rational arithmetic; 2,460 single-apport enumeration cases |
| X3 (w6) | Can a pause without added ink be distinguished from a refill? | balanced error rate 0.0598 at sigma 0.082; 0.0018 at sigma 0.05 | full-refill positive control called 100%; ablation windows; identifiable at sigma <= 0.05, partially at 0.082 |
| P1 (w7) | Is the Codex package merge-ready (reproducible code, mapping, attribution)? | 18/18 data files identical (1 differs only by a removed timestamp); mapping 20 rows: 12 answered, 7 extended, 1 not replayed | port check: 12 published X3 values within 2e-9; X2 0 mismatches; X1 12/12 predictions |

### 3.7 The Codex backlog - Q01-Q69 (65 workstreams, waves 9-21)

Wave 9 inventoried 84 distinct open questions (78 open, 6 stopped) in the parallel Codex repository, plus 9 pull requests and 0 issues (Q1, Q2). Waves 10-21 then addressed every question at least once: 5 were addressed directly, the rest partially (47) or documented as not addressable from text alone (32) at the wave-9 snapshot; by wave 21 all 84 had an entry in the record. Rows below are one per workstream, from contributions.csv.

| Q (wave) | Topic | Headline result |
|---|---|---|
| Q1 (w9) | Backlog inventory | 84 distinct questions (78 open, 6 stopped): 5 addressed, 47 partial, 32 not at the snapshot |
| Q2 (w9) | Issues and PRs | 0 issues ever; 9 PRs (8 open, 1 merged) |
| Q01 (w15) | Quill-gesture trial without the bench | 12/12 pre-registered predictions; port exact 0.05975 vs 0.0598 and 0.16875 vs 0.1688; dip z 0.176 reproduced by balanced z' 0.177 (residual 1.2e-7): not separable by volume |
| Q02 (w15) | Pause without ink | 36/36 proportionality cells (max deviation 1.2e-14 vs 1e-10); full dip called 100%; null BER exactly 0.5; no-exchange pause never called a refill |
| Q05 (w14) | Ring-order rules vs same-connection decoys | Best second-order rule orients 36/37/31/31 rings but is fooled 341/347/314 of 1,000 (expected 450-550); distance-2 rule fooled 1,000/1,000: NEGATIVE |
| Q06 (w15) | What a decoy-preserving test demands | 27/29 prediction cells (93.1%); every statistic is blind to at least one decoy level; h2 blind to all six; 2^433.7 arrangements preserve edges, lengths and lines |
| Q07 (w15) | Contemporary first-hand witness | 0 strict, 0 generous (23 inventoried, 14 attached, 1 dated strictly = f116v); 2 centuries between vellum (1404-1438) and first attached testimony |
| Q08 (w16) | Line-final comparison power | 0.32 (ZL), 0.46 (IT); 80% only at calibration weight 1.4-1.5; S155 counts reproduced exactly; data exclude weight > 1.29-1.32; 2.6-2.8 manuscript copies needed |
| Q09 (w16) | What would justify restarting | Naive L1 alignment 'demonstrates' on unrelated text 100%; corrected L3 calibrated (0-4%) and detects a true relation 93-100%; only held-out prediction counts |
| Q10 (w11) | Block regularity under unit choice | 5 of 13 unit definitions keep T = 4 and E = 1 (38%); 8 break; base config reproduces blocks.csv exactly (1,785 atoms) |
| Q11 (w11) | f75v/f76r inscriptions | 0 pre-registered linkage tests pass (A1 K = 1/9 p 0.699; B1 mean match 3.300 vs null 4.224): NEGATIVE (bounded) |
| Q12 (w16) | Reserved space before tall letters | Z = 0.049 (p 0.963); blank presence 0.144 above vs 0.142 below; power 0.876 for a 10%-of-lines mechanism: closed negatively |
| Q13 (w13) | Contact marks between leaves | Documented pair 33v-40r rank 6/49 (colour), 41/49 (blue); 6% of circular shifts equal it (limit 5%): fail; no class-B positive control exists, so unanswerable yet |
| Q14 (w13) | Stacking at numbering | Book arrangements producing the 24v-23v contact: none; stack 1/8; weak line-length hint 1.44 chars < 2.2 threshold, not replicated |
| Q15 (w13) | Strokes under quire marks | Mark 3: fit 0.992, check 0.929 (shift controls -0.227 to -0.014); mark 1: fit 0.841 < 0.90 |
| Q16 (w13) | Reclame (catchword) pair | m = 0 at all 14 true quire seams (3 transcriptions); page-level catchwords 0/223; 292 control pairs all m = 0, permutation p 1.0 |
| Q17 (w12) | Optional substitutions and the space above a line | 1000/1000 exact in ZL and IT on 12 imposed substitutions (OR 9); abstains 1000/1000 without effect; manuscript best 14.7 nats (p 0.001): f wins, k loses, but p also wins (OR 1.44-1.47) |
| Q18 (w16) | Space above a first line follows the previous paragraph | ZL S = 146.36 vs null 96.32 +/- 8.32 (p 0.00005); IT 137.97 vs 88.48 (p 0.00005); 6/6 sextiles positive; stratified OR 3.60 [2.48-5.05]: SUPPORTED |
| Q19 (w13) | Davis expansions f = te, p = ke | delta_f = -0.647 [-0.738, -0.552]; delta_p = -0.635 [-0.688, -0.577]; positive controls +0.447/+0.459; power 1.0: NOT supported (excludes half the te effect) |
| Q20 (w16) | Circle-presence table and line-to-hand assignment | AT table feasible in 68,256/80,640 = 84.6% of sign reallocations vs random median 93.2% (5th pct 77.6%); exclusive variant 0/80,640: not selective; line-level hand 67.5% vs chance 32.6% (p 0.002) |
| Q21 (w17) | Eight repeated zodiac weights | None instantiated in 3 transcriptions (shuffled texts: up to 133/499 on a page); max group occurrences 7 < 8 |
| Q22 (w12) | Repeated dose in one preparation | E1 whole-token T +0.00375 (p 0.2324) NOT significant; E2 p 0.0015 and E3 p 0.0005 pass Bonferroni; E2/E3 replicate in IT and GC; E1 does not |
| Q23 (w13) | What restores a plaintext from the fragment table | Voynich call 1.98 bits/word (2,644 competing types/token) vs Latin 10.15 (89.7% known-type); Latin call alone recovers 10.4% exactly (19.4% seen): not invertible |
| Q24 (w10) | All cuts at f56r, each sign once | R2: 1 unique witness; R1/R2e/R4: 0; ZL: 0; shuffled nulls 25-33%; raw p 0.035, not significant after Bonferroni |
| Q25 (w17) | Vocabulary of the depicted figures | Best p >= 0.1099 everywhere (threshold 0.0167), 719 ZL labels; 90% hapax labels: not identifiable |
| Q26 (w17) | Concept attribution to a generator row | Row-sharing 1.23% (1.04% exact) about 96 effective rows; 2 of 19 published couples in-model, 0 recovered; 2-3 certified couples would reach p about 1e-4 |
| Q27 (w11) | Which candidate row produced a form? | MAP 90.9% in simulation; ZL separators MAP 20/53 vs random 32/53 (p 0.0003); any candidate row 51/53; 31.1% of occurrences ambiguous |
| Q28 (w14) | Earlier anticipation and ee -> e | ee-deficit -15 to -18 points at >= 3 fields, Holm p <= 0.001, no decay with distance; deficit fillable within 3 fields (ZL) / 4 (IT) but association persists: not sufficient as an explanation |
| Q29 (w14) | Descender controls | Ink-gate coverage 34/51 = 66.7% (needs >= 75%); 56.9% accuracy over all labels; 50/51 right-edge diffs exactly 0 px: localization not independent |
| Q30 (w17) | Directed-assembly test | 0 of 3 generators recognised (Timm caricature, Schwartz, line-filling), though splice injection is found 20/20; loses sensitivity at 50% errors |
| Q31 (w17) | ee and dy co-occurrence | OR 0.45 (IT), 0.43 (ZL), 0.48 (common forms); no heterogeneity across hands 2/3 (p 0.84); far from line ends 0.40/0.38; power 96-99% at theta 0.45: real and form-specific |
| Q32 (w14) | EVA-free glyph spotting | 43/46 matched views have exact duplicates; ZL/IT boundaries differ on 27% of 2,226 lines; no true absence control among the 50 views |
| Q33 (w17) | Line end as a register for ambiguous signs | V = 0.244 outside paragraph-final lines; OR(am) 29.7; ZL/IT ambiguity at line end D = -0.024 vs threshold -0.05 |
| Q34 (w18) | Inflection grouping rules | Max 20/95 faces (threshold 48); random grouping means 38-95; held-out p >= 0.71; needs an external anchor |
| Q35 (w18) | Stroke grouping (cth/ch/ckh, sh, ee/eee) | Position homogeneity p < 1e-4 for the groups (not ii/iii); no purely textual criterion justifies grouping; v101 supports ch/cth/ckh as single glyphs and splits sh into 7: not closable from text |
| Q36 (w18) | S127 anagram family | Bag-channel Markov gain 0.038 (ZL), 0.025 (IT) vs Hebrew 0.85, Latin 0.44, Italian 0.67; exact witness passes calibration (C1 p 0.35/0.84/0.72); manuscript fails C1 (h2 z -603): refuted for every known natural language |
| Q37 (w18) | Key transfer from non-parallel texts | Frozen-key char/token accuracy 0.2277/0.0359 (bar 0.33/0.60); even true segmentation reaches 0.052 token accuracy; oracle staircase k* = none (k** only at all 23 letters, 0.6222) |
| Q38 (w10) | Does a repeated sign keep one value across words? | ZL +0.396; IT +0.401; GC +0.267; EVA units +0.126/+0.108 |
| Q39 (w18) | Hebrew-like repetition: length or repetition? | Length is the larger component in all 7 readings (50-75%); within-length residual 0.008-0.020; char readings repetition survives (rank 1); unit readings ambiguous (rank 36-47) |
| Q40 (w18) | A mark every eight words | 0.12% of interior signs explained (ZL); 0 in IT; planted mark control 27%: closed negatively |
| Q41 (w10) | Free-rearrangement readings | Context similarity of multiset classes vs matched random pairs: ZL 0.100 vs 0.087 (p 0.105); IT 0.106 vs 0.082 (p 0.033); GC 0.067 vs 0.092 (p 0.958): below the pre-registered midpoint 0.136 |
| Q42 (w19) | The 2016 Hebrew entry | 7/45 exact Hebrew words among 45 groups of f1r.2-28 (same as random, p 0.50); bag hits 26/45 (p 0.287); entry identified as Hauer & Kondrak TACL 4 p.84 section 5.4, reversed order, tav vs het (log10 P +3.62) |
| Q43 (w19) | Lengths-only leads | p = 0.11-1.0; >= 10 repeated forms read two ways in ZL and IT under every convention; disappears at 12 lines (0/128): cannot become a reading |
| Q44 (w19) | f103r red centres | 3/7 matches with Metonic phase (p 0.474); RMS rank 9/19 (p 0.474); positive control 7/7 (p 1/19); 1/19 power ceiling |
| Q45 (w19) | Independent reading from the route record | 0 of 10 I*-capable routes (22 routes: VAL 0, STP 2, BND 2, NAR 9, NEG 4, MIS 5): NEGATIVE_BLOCKED |
| Q46 (w19) | Restart conditions after the S101 stop | 0 of 3 met (each needs external information); 5 fake witnesses calibrated (0-5% false rejections); positive substitution control 95%; Naibbe true cipher never detected 0/100 |
| Q47 (w19) | S89 restart conditions | C1: 0 witnesses; C2: NOT MET (two 19-unit tables differ on 4/43 concordant groups) |
| Q48 (w14) | f68r1 inscription lengths | 6,048 admissible minimal prefix-free tables; median 355,687,428,096,000 (family minimum 70,572,902,400); 11/43 groups have a unique cut; ocfhey takes six cuts of lengths 3-5 |
| Q49 (w20) | What reopens a stopped lead? | Junction-test power at 10% true cuts 3.2% (88% at 50%): R3 fails for spaces; the three 12-Dec leads stay closed |
| Q50 (w20) | A third admissible okchdy | 2 admissible occurrences (the two known windows f78r.2, f83v.34; 27 exact tokens ZL, 20 IT): BLOCKED |
| Q51 (w14) | Junction test sensitivity and the multi-stem inventory | 0/500 hits at the null; 16/500 at 10%; 441/500 at 50%; 15,197/114,000 attested at 100%; D1 positive control FAILED as pre-registered |
| Q52 (w15) | f106r initials | 268/2,126 = 12.6% o/a types with an attested twin (52% frequency-weighted); 89 doublets same initial in ZL/IT |
| Q53 (w20) | Italian matched control | 51.5% exact words (same author) vs 93.2% Latin (published 93.1%); equal held-out cross-entropy 2.56 bits: cannot close positively, and not a model-size problem |
| Q54 (w15) | Whole-word and three-piece segmentation | HMM 10.7% vs 99.8% (Codex solver) on the positive control: HMM fails; three-piece solver 69.1% witness (Codex 70.3%); Voynich 5.667 bits ZL vs witness 5.315; bits criterion fails by 0.05 (ZL) / 0.10 (IT) |
| Q56 (w20) | Free paths between pages, context abbreviations | Order-2 gain Voynich 0.195 vs Latin 0.420; written order wins; 22/22 imposed grids on Latin; 0 grids accepted on Timm; 205/207 pages start a paragraph: no textual thread between pages |
| Q57 (w10) | Multi-spelling repertoire | Context delta ZL 0.050, IT 0.055 vs Latin/Italian 0.006-0.013; calibrated multi-spelling witness; edit-merge Latin R 0.98 vs Voynich 1.04-1.16: R not invariant (2,580 up / 2,634 down of 6,246 cases) |
| Q58 (w20) | Order-free content or message-free text? | 7 statistics invariant under word shuffle (max deviation 3.6e-15; F6 8e-4); 3 order statistics collapse (F4 0.184 -> -0.002); word-bigram generator without message reproduces F4 (0.179) but not position structure (0.0004 vs 0.0147): closed as an identifiability limit |
| Q59 (w20) | Words linked to green share or drawing size | None beyond chance for either trait; classifier no better than trait frequency; Currier control +0.674 bits (p 0.002) reproduces Codex +0.67: closed |
| Q60 (w21) | Label-object association with a better design | Held-out kind prediction ZL 0.325 vs null 0.323 [0.304-0.342] (p 0.571); IT 0.336 vs 0.338 (p 0.402); planted controls 97-100%: no claim (S4 prefix nymph/tube suggestive only: ZL p 0.038, IT p 0.008) |
| Q61 (w21) | Zodiac label form and ring | ZL p 0.50; IT p 0.84; inner-ring labels shorter by 0.83 signs ZL (p 0.0015) and 0.88 IT (p 0.0014): clause A negative, the ring affects label length only |
| Q62 (w21) | Re-reading before another fabrication gesture | 0 gestures pass joint admission (1 of 6 passes a setting); 13 measures opened for 11 closed; final 11 deviations vs 9 at v3; A pages: none beats v3's 7: recommendation confirmed |
| Q63 (w21) | Joint segmentation of signs, spaces, abbreviations | Space-boundary F1 0.78 vs 0.65 (Latin/Italian) at 10k tokens; BPE max F1 0.71 spaces; 'BPE solves spaces' rule not satisfied (no corpus reaches 0.80); spaces well determined, signs/abbreviations not identifiable |
| Q64 (w21) | Resource scaling after calibration | R2 0.0620; R3 0.0215; R4 0.0537; R5 0.0168 (R1 replicate 0.0355 exact) against bar 0.60: all negative |
| Q65 (w12) | Palaeographic workload of ZL/IT disagreement | 30,679/34,129 = 89.9% aligned tokens identical; 5,964 candidate discriminating loci; top substitution a/o 490 (26.1%) |
| Q69 (w21) | What counts as decisive progress? | Held-out suffix-class gain Voynich 0.0394 vs Latin 0.0367, Italian 0.0351, Timm 0.1411; MDL penalty 0.0625 > gain; positive control 0.035-0.037 < 0.10 threshold (test invalid by its own criteria): no family produces a reading |

Question coverage note: the backlog entries Q01-Q69 are not consecutive - the Codex repository numbers its own questions, and 63 of them were run as workstreams, plus the two wave-9 inventory rows Q1 and Q2 (65 rows in total). Every open question in the wave-9 map now has an entry in the record: closed, bounded, or documented as not decidable from text alone.

### 3.8 Synthesis (F0, F1, F1b, F2)

| ID (wave) | Question | Headline result |
|---|---|---|
| F0 (w6) | Which families survive five waves of measurement? | 0 of 6 established, 0 of 6 refuted (natural language, verbose cipher, hoax strained; constructed language, shorthand, glossolalia untested); h2 2.22 vs languages 3.08-3.14; S_dep 0.180 vs Latin 0.032; position NMI best family 0.0019 vs 0.0226 |
| F1 (w21) | Final decision matrix | Six families with qualitative status; 22 constraints K1-K22; 5 most surprising facts; 15 explicit non-findings; updated kill rules; no family established or refuted |
| F1b (w21) | Contribution ledger and top 5 | 117 workstreams; 112 pre-registered (95.7%, 107 dedicated files); controls: 76 known-answer, 21 control corpora, 9 null-only, 8 none, 3 source verification; replication applicable to 64: 38 yes, 23 partial, 3 no |
| F2 (final) | This final report | 127 workstreams across 23 waves; top 5; K1-K22; usage and runtime accounting; limitations and reproducibility |

The synthesis adds no new statistic: every number in F0, F1 and F1b is quoted from a wave report, and F2 (this document) quotes them in turn.

### 3.9 Wave 23 - solver recalibration and the unvalidated manuscript run

| ID (wave) | Question | Headline result |
|---|---|---|
| C3-unvalidated (w23) | What does the unvalidated solver produce on the manuscript? | Run at the project lead's request: best LM score -151,902 vs -251,241 for a shuffled null; mapping unstable (0.9% of 325 atoms share a top letter across 3 restarts, 5.7% mean pairwise); letter frequencies far from Latin (chi2 9,417, df 24). No validation is possible because the Naibbe calibration failed |
| C2b-annealing (w23) | Can annealing over the atom-to-letter key beat the C2 gate? | Token 0.147 / char 0.269 (C2: 0.035 / 0.228); with the true segmentation the same annealer reaches 0.822 / 0.880, so BPE atom granularity is the bottleneck. Also found that C2's 'trigram' LM was a unigram. FAILED the 0.60 / 0.80 gate |
| C2b-HMM (w23) | Can a bigram-aware HMM decoder beat the gate? | Token 0.081 / char 0.373; oracle segmentation 0.857 / 0.903; unsupervised segmentation is the bottleneck. FAILED |
| C2b-lexicon (w23) | Can Latin cribs anchor the key? | Token 0.050 / char 0.273; even the identity control fails (0.053) and perfect anchors propagate almost nothing (0.0-0.033). FAILED |

All three recalibrations failed the pre-registered gate, so none was applied to the manuscript; the unvalidated run stays descriptive only.

## 4. The constraint set any future hypothesis must satisfy (K1-K22)

Hard [H] constraints are replicated in at least two transcriptions, or proven order-invariant, or both. Soft [S] constraints are single-transcription, single-control or model-dependent. Every family must explain K1-K9 at minimum; K10-K22 further narrow the mechanism. Copied from synthesis/f1-matrix/DECISION_MATRIX_FINAL.md, where each item cites its wave folder.

| # | Constraint | Effect size | Source | Level |
|---|---|---|---|---|
| K1 | Low h2 with normal H1 | h2 2.225 ZL / 2.231 IT; lowest of 12 historical texts (2.830-3.286); H1 3.859 vs Naibbe 3.870 | wave3/c4-battery; wave1/c1-naibbe; wave12/p-historical-nulls | [H] |
| K2 | Uniquely high within-line glyph-boundary dependence | S_dep 0.180 ZL / 0.166 IT / 0.206 GC mapped; Latin 0.032, Naibbe 0.004, Timm 0.006; survives position (share 1.05), length (14%), packing (0%), inventory (0.178-0.200), disputed lines (0.172) | wave2/e1-bounds; wave8/t-audits; wave7/g1; wave8/h1-h2; wave8/h3-gc | [H] |
| K3 | Position grammar at two scales | line V 0.1127/0.1214/0.1039 (5x generators); paragraph-initial gallows OR 48.5 (82.2% vs 8.7%); reverse I(position; word identity) delta 0.172 vs Latin 0.016 | wave2/b6-line-grammar; wave4/b7-paragraphs; wave7/g1 | [H] |
| K4 | Section-linked vocabulary | 205 ZL-significant; 183/734 ZL, 189/705 IT, 199/705 GC native; Spearman 0.878-0.989; page-permutation max 16-33 | wave3/b5-sections; wave4/c6-robustness | [H] |
| K5 | Robust two-register split (Currier A/B) with different statistics | GMM k=2 ARI 0.857, split-half 0.896, cross-transcription 0.979; AUC 0.992; B S_dep 0.241 vs A 0.121; B h2 2.03 vs A 2.30 | wave4/d4-scribes; wave2/e3-replication; wave8/t-audits | [H] |
| K6 | Weak word-level order information | G 0.046 vs Latin 0.443; no lag-2 (-0.001, p 0.588); no paragraph chain (0.0047, p 0.230); 0/65 PMI pairs (Latin 17/20); suffix capture C 2.66/3.25 | wave5/b8-neighbors; wave5/b9-paragraph-chain | [H] |
| K7 | Labels and diagrams carry no demonstrated key | R 55 vs null 58.88, p 0.9993; no cross-diagram token; no label-object link beyond page style; no word-colour/size link | wave3/b3-labels; wave1/b2-zodiac; wave21/q60; wave20/q59 | [H] |
| K8 | No tested production family reproduces the fingerprint | 7 cipher/generator families, 0 pass the joint criteria; Schwartz S_dep -0.003; line-packing generators about 0; positional generator -0.003 vs 0.173 observed | wave5/c7-ciphers; wave3/c5-schwartz; wave8/h1; wave7/g3 | [H] |
| K9 | The dependence is not mediated by position, length, packing or transcription | shares 0.95-1.07; length 14.1%; packing 0.8-10% of the register, none of S_dep; GC and agreeing lines replicate | wave7/g1; wave8/t-audits; wave8/h1-h2; wave8/h3-gc | [H] |
| K10 | Within-word order is not exchangeable | S127 family refuted: bag channel G 0.038 ZL / 0.025 IT vs >= 0.44 for every language tested; uniform shuffle rejected (X2/df 74 vs 1.03 calibration) | wave18/q36 | [H] |
| K11 | Stable sign identity | skill +0.396 ZL / +0.401 IT / +0.267 GC (EVA); +0.126/+0.108 in units; Hebrew plain +0.130/+0.125; homophones k=2 +0.044..+0.072; per-word permutation about 0 | wave10/q38-stable-sign | [H] |
| K12 | Message-free generators match F4 but not F7 | word-bigram F4 0.179 vs 0.184, F7 0.0004 vs 0.0147; bag generator matches all order-free statistics exactly | wave20/q58 | [H] |
| K13 | 'No message' is unrefutable from text without a complexity bound | formal propositions (lookup generator; bag generator; model-class dependence) | wave20/q58 | [H] |
| K14 | Glyph-level HMM gain is cipher-like | +1.647 ZL vs Naibbe +1.699 (0.052 apart), Latin +0.715, Italian +0.720 (about 0.9 apart); word level unvalidated (controls fail) | wave10/p-hmm-gain | [H] |
| K15 | Lexical clustering (I_MZ) is high but topic-explainable | ZL +0.257, IT +0.290 vs Latin +0.140, Italian +0.109, Naibbe -0.032; language-free topic model +0.208 | wave10/p-mz-test | [S] |
| K16 | Edge-glyph coupling is generic and weakest here | ZL 0.240 vs Latin 0.580; historical min 0.513 vs Voynich 0.249 (lowest of 12) | wave2/e1-bounds; wave12/p-historical-nulls | [H] |
| K17 | Line-final -dy is register-dependent | pooled OR 0.838 (ZL, p 1.3e-4); Currier A 2.186 vs B 0.695 | wave2/e3-replication | [H] |
| K18 | Line end is a morphological, not metrical, slot | syllables V 0.079; last-two-chars V 0.341 (prose 0.045, hexameter 0.209); N_eff 17.6 vs 4.7 hexameter | wave6/b10-meter | [H] |
| K19 | The space layer is well determined | 93.4% boundary agreement ZL/IT; recovery F1 0.776/0.752 vs Latin 0.652 / Italian 0.646; boundary entropy +0.931 bits | wave21/q63 | [H] |
| K20 | No object or colour key in labels or words | label-object association at page-style level only; no word linked to colour or drawing size | wave21/q60; wave20/q59; wave3/b3-labels | [H] |
| K21 | Homophonic ambiguity is intrinsic to the Naibbe family | any 2+ homophones/letter over 25 EVA signs is ambiguous at plaintext length 1; 57.8% of ZL word types ambiguous (median 2 decodings) | wave12/p-super-unicity | [S] |
| K22 | Multi-spelling repertoire is not excluded | R not invariant; edit-1 merge of Latin reaches R 0.984 vs Voynich 1.042-1.163; context interchangeability delta 0.050 ZL / 0.055 IT vs Latin 0.006 / Italian 0.013 | wave10/q57-multi-spelling | [S] |

Caveats that must travel with the table: K3's position NMI is line-model dependent (percentile 72.7-90.9 with source lines, instead of 100, under matched line lengths) (wave12/p-historical-nulls); K11's Hebrew affinity is unit-convention dependent (rank 36-39 in merged units) (wave18/q39); K2 is a property of whole-glyph identities (a stroke-minimal inventory collapses it to 0.071) (wave8/t-audits).

## 5. What was NOT established, and open problems

Stated plainly, because the negatives are deliverables.

1. **No decipherment, no meaning, no identified language, cipher or generator.** Not one word of MS 408 has a verified meaning after this run.
2. **No hypothesis family established or refuted**, and no probability assigned to any. The statuses (Leading / Plausible / Strained / Disfavoured, with '(untested)' where no control corpus exists) are qualitative.
3. **No mechanism reproduces K2 and K3 simultaneously.** The two unexplained anomalies have no candidate mechanism that produces both: the wave-22 hunt bounded position-state Markov families at 0.016 bit, template grammars at 0, boundary merging below 0.065, and abbreviation below 0.041, while a context cipher can manufacture S_dep but then misses h2 and position NMI.
4. **No control corpus for constructed language, shorthand or glossolalia.** Those three family rows rest on qualitative reasoning only.
5. **No matched medieval natural-language control for S_dep/F7.** The historical suite uses modern editions; verse and liturgical Latin were never run.
6. **No bounded-parameter meaningless generator matching the joint fingerprint.** Q58 proves this cannot be settled by text alone in principle: for every finite text a message-free lookup generator matches every statistic.
7. **No proof that the manuscript is meaningful or meaningless.**
8. **No reliable five-hand structure from text.** Only Currier A/B is recovered (ARI 0.857); the BIC-best k=6 solution is at the 47th percentile of a structureless null. This does not refute Davis's five hands; text statistics simply do not recover them (wave4/d4-scribes).
9. **No physical production findings.** Ink, pigment and retouching tests are at their sensitivity limit in the Yale scans; pen and refill questions need a real bench (waves 5-6, 13-15).
10. **No label or diagram key, no word-object link, no word-colour or word-size link** (waves 1, 3, 4, 20, 21).
11. **No external witness, gloss, second copy or documented method.** The documentary record contains none; several questions close as 'not decidable from text alone' for that reason (Q46, Q47, Q49, Q58, Q63, Q69).
12. **No validated solver.** C2 never cracked the Naibbe control (3.5% token accuracy vs 60% required); the word-level HMM estimator fails its known-answer controls; super-unicity is bounded only; resource scaling reaches at most 6.2% token accuracy (wave2/c2-solver; wave10/p-hmm-gain; wave12/p-super-unicity; wave21/q64).
13. **No independent evidence beyond three transcriptions of one manuscript.** ZL, IT and GC agree more than chance but share source and script.
14. **No physical page-order confirmation.** The Layfield-Davis reordering is not supported by order-sensitive statistics (effect about 0.01-0.02 SD) (wave4/d3-page-order).

### Open problems, in priority order

The single test that would most move each family (from F1):

- **Natural language**: S_dep + F7b on matched verse Latin (hexameter) and on a line-faithful 15th-century manuscript corpus. MDE at 5,000 words is 0.006 bits, so power is ample.
- **Verbose cipher**: resegmentation of a continuous Latin cipher stream into Voynich-like words, plus position-conditioned homophones; decision at F4 0.10 / F7b 0.0113.
- **Hoax / meaningless**: a bounded (<= 50 parameters) meaningless generator tested jointly on F4 >= 0.15, F7b >= 0.020, h2 <= 2.5, register V >= 0.10.
- **Conlang / shorthand / glossolalia**: any control corpus; plus an MDL stem/affix paradigm analysis for conlang morphology.
- **Physical**: multispectral imaging of the 203 canvases without MSI, and filmed quill trials on a bench (Q01, Q02 requirements are quantified).

Any family that cannot explain the paragraph-initial slot (OR 48.5), the section registers (K4) and the A/B modulation of S_dep (0.121 vs 0.241) is incomplete, whatever its other merits. Any proposed reading must pass the Q69 gate: held-out pages, then variants, then passage grammar, then external confirmation, in that order, with decoy rejection and abstention (wave21/q69).

## 6. Usage and runtime

### 6.1 Model and context

| Quantity | Value |
|---|---|
| Model | subq/subq-savant-1.4 (the model that ran every subagent) |
| Cache hit ratio | 93% at 21:49 (16.0m cached, 0 new); 100% at 07:30 (731k cached, 0 new) |
| Token totals (SubQ console, account level, 16-17 Dec) | 1,073,583,179 input + 10,328,114 output = 1,083,911,293 tokens, 10,589 requests (exported CSV, synthesis/f2-report/data/subq-usage-console.csv) |
| Runtime session counter | 53.6m (16 Dec, by 21:49) and 17.9m (17 Dec, by 07:30): a session-level normalized aggregate, far below the console because it does not count every request's full input, including cached re-reads |
| Compactions | not exposed by the runtime; cannot be reported |
| Per-run token counts | not exposed by the runtime; the per-wave figures are an allocation (section 6.3) |
| Fallback configured | microsoft-foundry/gpt-6-luna (RUNTIME_NOTES.md; the records available do not show whether it was ever engaged) |
| OpenClaw version | 2026.12.12 (7ee53db) |

The honest limits of this accounting: the Gateway exposes session-level aggregates, not per-subagent counts. The console figures are the measured account totals; the per-wave split is an allocation (section 6.3), not a measurement.

### 6.2 Subagent calls per wave

From USAGE.md (one call per workstream). Retries are not separately recorded there.

| Wave | Calls | Workstreams | Wave | Calls | Workstreams |
|---|---|---|---|---|---|
| 1 | 6 | A1 B1 B2 C1 D1 E2 | 12 | 6 | P-POSKEY (retry) P-HIST P-SUPERUNI Q17 Q22 Q65 |
| 2 | 4 | B6 C2 E1 E3 | 13 | 6 | Q13 Q14 Q15 Q16 Q19 Q23 |
| 3 | 6 | A2 A3 B3 B5 C4 C5 | 14 | 6 | Q05 Q28 Q29 Q32 Q48 Q51 |
| 4 | 6 | A4 B4 B7 C6 D3 D4 | 15 | 6 | Q52 Q54 Q01 Q02 Q06 Q07 |
| 5 | 6 | A5 B8 B9 C7 D2 D5 | 16 | 6 | Q08 Q09 Q12 Q18 Q20 Q21 |
| 6 | 6 | B10 D6 F0 X1 X2 X3 | 17 | 6 | Q21 Q25 Q26 Q30 Q31 Q33 |
| 7 | 6 | E4 G1 G2 G3 P1 D7 | 18 | 6 | Q34 Q35 Q36 Q37 Q39 Q40 |
| 8 | 6 | T D7 H1 H2 H3 A6 | 19 | 6 | Q42 Q43 Q44 Q45 Q46 Q47 |
| 9 | 2 | Q1 Q2 | 20 | 6 | Q49 Q50 Q53 Q56 Q58 Q59 |
| 10 | 6 | P-HMM P-MZ Q24 Q38 Q41 Q57 | 21 | 6 | Q60 Q61 Q62 Q63 Q64 Q69 |
| 11 | 6 | P-17SIG Q10 Q11 Q27 TH80 | 22 | 6 | M1 M2 M3 M4 M5 M6 |

Total: 120 calls recorded in USAGE.md for waves 1-21, plus 6 in wave 22 = 130 workstream calls across 23 waves.

### 6.3 Estimated requests and input tokens per wave

Method: the SubQ console export for 16-17 December gives **1,083,911,293 tokens** (1,073,583,179 input + 10,328,114 output, cached input included) and **10,589 requests**. Allocated over the 133 recorded calls (130 workstreams + 3 synthesis): about **8.1m tokens and 80 requests per subagent call**. Each subagent runs many model requests in its tool loop, re-sending its growing context, mostly cache hits. This is an ESTIMATE with roughly +/-40% uncertainty per wave; the console total is measured, the split is an allocation. The console total also includes orchestration turns, hourly report runs and other background jobs on the same account.

| Wave | Subagent calls | Requests (est.) | Input tokens (est.) |
|---|---|---|---|
| 1 | 6 | ~478 | ~48.9m |
| 2 | 4 | ~318 | ~32.6m |
| 3 | 6 | ~478 | ~48.9m |
| 4 | 6 | ~478 | ~48.9m |
| 5 | 6 | ~478 | ~48.9m |
| 6 | 6 | ~478 | ~48.9m |
| 7 | 6 | ~478 | ~48.9m |
| 8 | 6 | ~478 | ~48.9m |
| 9 | 2 | ~159 | ~16.3m |
| 10 | 6 | ~478 | ~48.9m |
| 11 | 6 | ~478 | ~48.9m |
| 12 | 6 | ~478 | ~48.9m |
| 13 | 6 | ~478 | ~48.9m |
| 14 | 6 | ~478 | ~48.9m |
| 15 | 6 | ~478 | ~48.9m |
| 16 | 6 | ~478 | ~48.9m |
| 17 | 6 | ~478 | ~48.9m |
| 18 | 6 | ~478 | ~48.9m |
| 19 | 6 | ~478 | ~48.9m |
| 20 | 6 | ~478 | ~48.9m |
| 21 | 6 | ~478 | ~48.9m |
| 22 | 6 | ~478 | ~48.9m |
| 23 | 4 | ~318 | ~32.6m |
| synthesis | 3 | ~239 | ~24.4m |
| **Total** | **133** | **10,589** | **~1,084m** |

Sum matches the console export: about 1.08 billion input tokens (cached and uncached) over 10,589 requests across 23 waves and the synthesis.

## 7. Limitations and reproducibility

### 7.1 Repo layout, scripts and git history

- **Layout.** The project root contains PLAN.md, STATE.md, PROGRESS.md, USAGE.md, RUNTIME_NOTES.md, REPORT_REQUIREMENTS.md, README.md; wave folders wave1/ to wave22/; and synthesis/ (f1-matrix, f1b-ledger, f2-report). Each workstream folder follows the same pattern: PRE-REGISTRATION.md, REPORT.md, src/ (the analysis code) and data/ (the inputs and outputs it produced). Shared inputs were read-only; each workstream wrote only inside its folder.
- **Scripts.** The analyses are Python scripts per workstream (e.g. wave2/b6-line-grammar/src/analyze.py). The ledger pipeline is synthesis/f1b-ledger/build_ledger.py and extract_digests.py. The only helper at the root is scripts/push.sh. This final report adds no computation: every number is quoted from a wave report, the matrix or the ledger.
- **Git history.** The repository has 24 commits at the time of writing: the foundation commit (plan, state, progress, usage ledger, wave 1), then one commit per wave, a synthesis commit (final matrix and contribution ledger), and the wave 22 mechanism-hunt commit on top. The working tree was clean when this report was written. Remote: github.com/broosterone/voynich-manuscript-savant. Size: about 740 MB, 4,741 files.
- **Gaps.** Two folders have no REPORT.md because their runs failed and were retried elsewhere: wave7/d7-f116v (retried as wave8/d7) and wave11/p-position-key-solver (retried as wave12/p-poskey). Wave 22 was committed after the synthesis documents were written; the F1b aggregates therefore cover 117 workstreams, while this report covers 123.

### 7.2 Limitations

- **Access.** No workstream had access to the original manuscript; all work used the three public transcriptions and the Yale digital images.
- **Non-independence.** ZL, IT and GC are three readings of one manuscript, not independent evidence.
- **Controls are caricatures.** Timm/Schinner, Rugg and Schwartz are approximations of their authors' methods, not their own code; a negative against a caricature is weaker than against the original.
- **Model-dependent statistics.** Position NMI depends on the line model; Hebrew affinity on the unit convention; the word-level HMM is unvalidated; K2 depends on whole-glyph identities.
- **Heterogeneous gain indexes.** The ledger's gain column mixes bits, odds ratios, Cramér V, z and percent accuracy; no cross-workstream composite exists.
- **Missing primary runs in wave 22.** The M6 audit records that M3's registered 20k S5 run and parts of M4's results are absent (M4 runner attempts exited with rc=137); the M numbers above are the ones each report states, and M6's caveats apply.
- **Status labels are judgments.** Leading / Plausible / Strained / Disfavoured are qualitative; the families overlap (shorthand is an encoding, a conlang may resemble glossolalia, a hoax may contain structured pseudo-language).
- **No external witness exists**: no gloss, no second copy, no documented contemporary method.

## Appendix - Deliverables of this report

- synthesis/f2-report/REPORT.md - this document.
- synthesis/f2-report/ABSTRACT_FR.md - the short French abstract.

Upstream synthesis files it relies on: synthesis/f1-matrix/DECISION_MATRIX_FINAL.md, synthesis/f1-matrix/REPORT.md, synthesis/f1b-ledger/REPORT.md, synthesis/f1b-ledger/TOP5.md and synthesis/f1b-ledger/data/contributions.csv.
