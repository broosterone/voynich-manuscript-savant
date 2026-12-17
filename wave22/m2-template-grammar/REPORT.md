# M2 template grammar - REPORT

Workstream M2 (template grammar), wave 22, Voynich assault, 2026-12-17.
Folder: `wave22/m2-template-grammar/`. Pre-registration: `PRE-REGISTRATION.md`
(written before any S_dep, position-NMI, h2 or hapax statistic was computed).
No word is assigned a meaning.

## Résumé (français)

Une grammaire à gabarits (préfixe + radical + suffixe) ajustée sur la structure
interne des mots du manuscrit de Voynich et calibrée sur son économie lexicale
(N = 38 718 jetons, V ~ 7 000, hapax ~ 0,68) ne reproduit pas la dépendance de
frontière pré-enregistrée S_dep = 0,18 bit : elle donne 0,00 +/- 0,00 bit, soit
un écart de 0,18 bit au critère (+/- 0,02). Le conditionnement par la position
reproduit la grammaire positionnelle (NMI 0,0097 contre 0,0107 observé) mais
laisse S_dep à zéro. Seule une chaîne de Markov de premier ordre sur les
gabarits atteint 0,189 bit, ce qui montre que l'anomalie est inter-mots (un
modèle de bigrammes), pas intra-mot. Verdict : la grammaire à gabarits n'est pas
un mécanisme pour S_dep.

## Question

Can a slot-template grammar (e.g. qo + stem + suffix) reproduce the within-line
boundary dependence S_dep = 0.18 bits that no tested cipher or generator has
reproduced? Pre-registered criterion: the generator's mean S_dep must be within
0.02 bits of 0.180 to count as a mechanism. A pure unigram generator is the
required zero control.

## Data

Read-only source: `tmp/voynich-2026-12-16/ZL3b-n.txt` (EVA-), parsed with the
IVTFF parser and restricted to paragraph-type (P) lines, tokens filtered to
`^[a-z]+$` (B6/E1/G1/G3 convention): 4,130 lines, 34,863 tokens, 7,022 types,
4,776 hapax types (0.680), h2 = 2.207, position NMI = 0.0107, S_dep = 0.1839
(this pipeline, 999 permutations; E1 reports 0.1800 on the full ZL token set,
G1 0.1857 on P-lines - the small differences are the token filter and corpus
scope). The task target 0.18 is used for the pre-registered decision rule.

## Method

**Segmentation (word structure).** Every ZL token is cut as onset + stem +
suffix. Onset = `qo` if the word starts with qo, else the longest match among
`cth ckh cph cfh ch sh`, else the first character. Suffix = longest match among
the B6 classes `edy dy aiin ey ol ar al or in`, else the last character. Stem =
the remainder. 96.1% of tokens reconstruct exactly. The inventory has 29
onsets, 31 suffix classes, 2,101 stems and 476 observed (onset, suffix)
templates; the free slot product would allow 1.9M types against 7,022 observed.

**Generators** (line lengths = ZL P-line lengths cycled to 38,718 tokens; 20
replicates each, seeds 20261216+r):

- **UNI** - words i.i.d. from the ZL unigram (zero control).
- **TPL-MARG** - onset, stem, suffix drawn independently from ZL marginals.
- **TPL-COND** - template (onset, suffix) from the ZL joint, stem from a global
  inventory.
- **TPL-POS** - same but template drawn from position-specific distributions
  (first / middle / last), G3-style.
- **TPL-CHAIN** - first-order Markov chain over templates, using the observed
template transition matrix (ceiling, not a mechanism claim).
- **COPY** - unigram with 10% copy of the previous word (pre-registered
  positive control).

Stem distributions are an offset-Zipf mixture `(1-eps)(i+b)^-a + eps/K` over
stems ranked by ZL frequency, with `(a, K, eps)` calibrated per generator to the
ZL token/type economy (V and hapax share, target 7,022 and 0.680): TPL-MARG
(1.75, 2101, 0.04) gives V = 6,958, hapax 0.678; TPL-COND/POS/CHAIN
(1.72, 700, 0.05) gives V = 6,996-7,017, hapax 0.680-0.681 (`data/calibration.json`).
Post-hoc additions (clearly not pre-registered): **COUPLED** (unigram text where,
with probability 0.2, the first glyph of the next word is set equal to the last
glyph of the previous word) and **TPL-REP(q)** (with probability q copy the
previous template, else draw from the marginal).

**Statistics.** S_dep = I(last glyph of w_i ; first glyph of w_{i+1}) over
within-line adjacent pairs minus the mean over within-line shuffles of the second
member (99 permutations per generated replicate, 999 for ZL; E1/G3 definitions,
`src/vstats.py`). Position NMI = I(B6 suffix class; first/middle/last) /
H(suffix) on lines with >= 2 words (G3 definition). h2 = H(g_{i+1} | g_i) over
within-word adjacent glyph pairs. Hapax share = share of types occurring once.

## Results

### 1. Pre-registered verdicts (S_dep in bits, mean +/- sd, 20 replicates)

| generator | S_dep | distance to 0.18 | verdict (|S_dep-0.18| <= 0.02) |
|---|---|---|---|
| ZL reference | 0.1839 | 0.004 | - |
| UNI (control) | -0.0021 +/- 0.0005 | 0.182 | NOT A MECHANISM (control gives 0, as required) |
| **TPL-MARG (primary)** | **-0.0000 +/- 0.0006** | **0.180** | **NOT A MECHANISM** |
| TPL-COND | -0.0019 +/- 0.0006 | 0.182 | NOT A MECHANISM |
| TPL-POS | -0.0027 +/- 0.0005 | 0.183 | NOT A MECHANISM |
| TPL-CHAIN (ceiling) | 0.1890 +/- 0.0035 | 0.009 | within criterion, but pre-registered as a ceiling, not a mechanism |
| COPY (control) | -0.0014 +/- 0.0005 | 0.181 | positive control failed |

**The pre-registered answer to the task question is NO**: a slot-template
grammar generates words independently, so its boundary dependence is zero - the
same as the unigram control - 0.18 bits away from the Voynich value, nine times
the equivalence margin. Position conditioning does not help.

### 2. Secondary structure

| generator | position NMI | h2 | hapax | V |
|---|---|---|---|---|
| ZL | 0.0107 | 2.207 | 0.680 | 7022 |
| UNI | 0.0001 | 2.204 | 0.374 | 5332 |
| TPL-MARG | 0.0001 | 2.758 | 0.678 | 6958 |
| TPL-COND | 0.0001 | 2.717 | 0.680 | 6996 |
| TPL-POS | **0.0097** | 2.719 | 0.681 | 7017 |
| TPL-CHAIN | 0.0001 | 2.728 | 0.680 | 6870 |

- **Position grammar**: only TPL-POS carries it (0.0097 vs 0.0107 observed), as
  it must by construction; this validates the position measurement.
- **h2**: the template grammars overshoot (2.72-2.76 vs 2.207). Independent
  slots destroy within-word glyph predictability: the observed word structure
  is far more constrained than a free slot product. Matching V and hapax
  required a heavily truncated, flat-tailed stem inventory; even then the
  internal transition entropy is wrong. Template independence is therefore not
  a good model of the word economy either.
- **Economy**: V and hapax were matched to ZL within 1.5% and 0.005
  respectively by construction (calibration), so they do not discriminate
  between generators.

### 3. Where the dependence can live (ceiling)

TPL-CHAIN uses the observed template-transition matrix and reproduces S_dep
(0.189 vs 0.184 reference, 103%). The entire boundary anomaly is therefore
expressible as a first-order dependency between the templates of adjacent
words - i.e. it is an inter-word bigram effect, not a property of word-internal
slot structure. The transition matrix is a descriptive ceiling (476 x 476
rows, thousands of counts); it is not a template grammar in the sense of the
hypothesis.

### 4. Post-hoc controls (not pre-registered)

- **COUPLED** (explicit injection): S_dep = 0.2876 +/- 0.0043. The statistic
  does detect a real A->B coupling; the zero results above are not a blind
  measurement.
- **COPY** failed as a positive control: copying 10% of whole words leaves
  S_dep at -0.0014. Word repetition does not couple the last glyph of w_i to
  the first glyph of w_{i+1}; S_dep is specific to cross-word edge coupling.
- **TPL-REP(q)**: q = 0.02 / 0.05 / 0.1 / 0.2 / 0.4 gives S_dep =
  -0.002 / -0.002 / -0.001 / 0.002 / 0.014. Even copying the previous template
  40% of the time is an order of magnitude short; reaching 0.18 would need
  q far above 1. Adjacent template repetition is not a viable mechanism.

## Interpretation

A slot-template grammar is a word-internal factorization: it can create
correlations between the beginning and end of the *same* word (the observed
edge coupling is real and large), but it draws each word independently of its
neighbour. The within-line permutation null removes marginals and line-level
registers, so nothing word-internal can produce S_dep. The measurements confirm
this exactly: all three genuine template grammars sit at 0.00 bits, and even an
implausibly strong template-repetition rule stays below 0.02.

The only template construction that reaches 0.18 is a first-order chain over
templates, which is a word-bigram model in disguise. So the Voynich boundary
dependency is not explained by morphology-as-templates; it requires an explicit
inter-word dependency mechanism (transition grammar, copying, or syntax). This
workstream adds a clean negative to the assault record: template structure, even
when calibrated to the full token/type economy and conditioned on position,
cannot be the source of S_dep = 0.18.

## Files

- `PRE-REGISTRATION.md` - hypotheses, generators, decision rule, written first.
- `src/` - `vstats.py` (E1/G3 statistics), `tpllib.py` (segmentation, model,
  generators), `calibrate.py`, `run.py`, `extra.py`, `ivtff.py`.
- `data/` - `calibration.json`, `results.json`, `extra.json`, `summary.md`.
