# D7 f116v retry - REPORT

Voynich assault, wave8, workstream D7. Folder: `wave8/d7-f116v-retry/`.
Date: 2026-12-16. Executor: SubQ Savant 1.4 subagent. No manuscript image was
consulted (no vision channel in this run).

## Question

What is written on f116v, which characters belong to the Voynich script and
which to the Latin script, and which published readings of the Latin-script
words are supported? This is a descriptive audit only: no word is assigned a
meaning and no decipherment is claimed.

## Data

| ID | Source | Kind | Local file |
|----|--------|------|------------|
| S0 | ZL3b-n.txt, `<f116v>` block, lines 8499-8510 | shared corpus transcription | `data/zl-f116v-block.txt` |
| S1 | voynich.nu f116v interlinear page (J. Stolfi, U transcription, last edited 1998-12-19) | web page, fetched 2026-12-16 | `data/voynich-nu-f116v_tr.txt` |
| S2 | Voynich Ninja "f116v wiki project", thread 710 (2016) | forum wiki, fetched 2026-12-16 | `data/voynich-ninja-710.html` |

Dictionary checks: exactly two Wiktionary lookups (`valde`, `valsch`),
recorded in `data/dictionary-notes.md`. No other dictionary was consulted.

## Method

1. **Extraction** (`src/extract_zl_f116v.py`). The `<f116v>` block is copied
   verbatim with its source line numbers. In ZL the page has one text line,
   `<f116v.1,@Lx> oror.sheey<!valsch vbren so nim gaf mich o>`, preceded by
   three comment lines that describe the extraneous writing of L0-L2. These
   are the four written lines (Stolfi's L0-L3).
2. **Script marking** (same script). A token is **V** (Voynich script) if it
   lies in the text line and is EVA-encodable; every other token is **L**
   (Latin script / "Michitonese"), and a bare `+` is a separator. IVTFF
   markup is not manuscript text: `<...>` is an uncertain reading, `*` an
   illegible character, `<!...>` a transcriber comment, `.` an EVA word
   space.
3. **Readings** (`data/readings.csv`). A reading is included if it is a
   line-level or named-segment transcription attributed to a named author or
   to the Ninja wiki page. Free decipherments without a letter-level reading
   are excluded (Pietro d'Abano pun, Michael Voynich pun, anagram theories).
4. **Anchors** (`data/anchors.csv`, `src/tabulate_readings.py`). Each anchor
   is one alternative at one position. Every claimed supporting reading is
   machine-verified by token-sequence matching (`*` and `?` are wildcards
   inside a token; a multi-token anchor must span consecutive tokens). Failed
   claims are reported, never silently dropped.
5. **Convergence rule** (pre-registered). An alternative is convergent iff at
   least two reading rows from different attributed origins support it. S2 is
   a collective wiki that visibly reproduces some S1 readings, so convergence
   is an upper bound on independence.

## Results

### 1. The four lines, verbatim from ZL3b-n.txt

The exact source lines (line numbers are those of ZL3b-n.txt):

```
8504: # p*clabc* nomon nucor*v
8506: # + nuchicon oladab<yd> + multo<d> + tc + c<h>vc + porta<d> + n +
8507: # fix + marix + mocix + vix + ahra + maria +
8508: <f116v.1,@Lx>     oror.sheey<!valsch vbren so nim gaf mich o>
```

The verbatim four lines are stored in `data/zl-four-lines.txt` (L3 there is byte-identical to source line 8508). Script marking:

| Line | Text as read (comment body for L0-L2; L3 split at its comment) | Script marking |
|------|-----------------|----------------|
| L0 | `p*clabc* nomon nucor*v` | all **L** (2 tokens contain `*` = illegible) |
| L1 | `+ nuchicon oladab<yd> + multo<d> + tc + c<h>vc + porta<d> + n +` | all **L** (4 tokens with uncertain `<...>`) |
| L2 | `fix + marix + mocix + vix + ahra + maria +` | all **L** |
| L3 | `oror.sheey` + comment `valsch vbren so nim gaf mich o` | `oror` **V**, `sheey` **V**; all comment words **L** |

L3 is the only line with Voynich-script text, and it is only its first two
words. S1 says the same: "Only the first two words of line 3 look like
Voynichese."

### 2. Script split (ZL text, glyph slots)

| Measure | Voynich script (V) | Latin script (L) |
|---------|--------------------|------------------|
| tokens | 2 | 23 |
| glyph slots (letters/digits, `*` counted as an illegible slot) | 9 | 104 |

38 tokens in total: 2 V, 23 L, 13 separators (`+`). Four L tokens carry
uncertain `<...>` characters and two L tokens contain `*` (illegible).

### 3. Published readings of the Latin-script words

25 reading rows from 3 sources (24 published readings plus the ZL transcription): L0 3, L1 9, L2 5, L3 8. S0 = ZL, S1 = voynich.nu,
S2 = Ninja wiki. Non-standard characters are Stolfi's glyph codes:
`{8a}` = "a" with faint dot, `{96}` = u/n with macron, `{87}` = c with
serif, `¡` = r-like stroke, `ò` = o-like, `‡` = uncertain glyph,
`8` = d/a ambiguity, `^` = partially obscured.

**L0**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Stolfi U, 1998 | `p**labo*.pin{8a}n.pati*er` |
| S2 | Ninja wiki, 2016 | `poxleber umen putriter` |
| S2 | Ninja wiki, 2016 | `p**labo* pinŠn pati*er` |

**L1**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Newbold, 1921 | `michiton oladabas multos te tccr cerc portas` |
| S1 | Brumbaugh, 1978 | `(...)con olada ba` (fragment, anagram) |
| S1 | Stolfi U, 1998 | `nuchiton.ola6{8a}ba8.+.m{96}Lcò8.+.te.+,tar.cev{87},+.porta8.+M++-` |
| S2 | Ninja wiki, 2016 | `michiton oladabas + multos + te + tccr cerc + portas + M +` |
| S2 | Ninja wiki, 2016 | `an chiton olei dabas + multas + tc + tta cere + porta8 + n +` |
| S2 | Ninja wiki, 2016 | `nuchiton ola dabas + miltos + cc + tav terc + noovca8` |
| S2 | Ninja wiki, 2016 | `anthicon ola6..ba8. + m–Lcò8 + + tar cev‡ +` |
| S2 | Ninja wiki, 2016 | `anchiton + mlco8 + + tar tere +` |
| S2 | Ninja wiki, 2016 | `ancicon` |

**L2**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S1 | Stolfi U, 1998 | `siX+*j{96}ariX+moriX+,v¡X+abta+ma+ria+-` |
| S2 | Ninja wiki, 2016 | `fix + man IX + mor IX + vix + altra + matura +` |
| S2 | Ninja wiki, 2016 | `siX + j?ariX + moriX + viX + abta + ma+ria +` |
| S2 | Ninja wiki, 2016 | `sis + marix + mo*ix + + alma + mama` |
| S2 | Ninja wiki, 2016 | `ix + andiix + + abia + ma(+)na +` |

**L3**

| Src | Attribution, year | Reading |
|-----|-------------------|---------|
| S0 | ZL3b-n.txt, 2025 | `valsch vbren so nim gaf mich o` |
| S1 | Panofsky, 1954 | `so nim geismi[l]ch o` |
| S1 | Guy, 1996 | `valde` (first word only) |
| S1 | Stolfi U, 1998 | `oror.sheey val8e^,vbreY-{gap}so.nim.gas.mich.o` |
| S2 | Ninja wiki, 2016 | `pals en pbrey so nim geismich o` |
| S2 | Ninja wiki, 2016 | `val8e^, vbreY o mm gas mich` |
| S2 | Ninja wiki, 2016 | `valsen ub ren gal` (partial) |
| S2 | Ninja wiki, 2016 | `pal8ch ubven` (partial) |

Note: voynich.nu attributes Panofsky's reading to the "second line"; its wording (`so nim geismi[l]ch o`) matches L3, which is how it is mapped here.

### 4. Convergence

58 anchor alternatives were tested; every claimed support was verified
against the raw reading (0 claim failures).

| Result | Count | Share |
|--------|-------|-------|
| alternatives with >= 2 supporting readings | 22 | 37.9% |
| alternatives with exactly 1 supporting reading | 36 | 62.1% |
| alternatives with 0 supporting readings | 0 | 0% |

Controls: the positive anchors `oror` and `sheey` both match S1's L3
reading; the negative control `zwickelbromm` matches no reading.

The only alternatives with 3 or more supporting readings:

| Line | Position | Alternative | n | Supporting readings |
|------|----------|-------------|---|---------------------|
| L3 | 7 | `o` | 5 | S0-01, S1-06, S1-08, S2-13, S2-14 |
| L3 | 3 | `so` | 4 | S0-01, S1-06, S1-08, S2-13 |
| L3 | 4 | `nim` | 4 | S0-01, S1-06, S1-08, S2-13 |
| L1 | 4 | `te` | 3 | S1-02, S1-04, S2-03 |
| L1 | 5 | `tar` | 3 | S1-04, S2-06, S2-07 |
| L3 | 6 | `mich` | 3 | S0-01, S1-08, S2-14 |

All other convergences have exactly two supports, e.g. L1 `michiton`
(S1-02; S2-03), L1 `oladabas` (S1-02; S2-03), L1 `portas` (S1-02; S2-03),
L2 `six`/`morix` (S1-05; S2-10), L3 `val8e`/`vbrey` (S1-08; S2-14).
In most of these the two supports are Stolfi plus the Ninja wiki, or Newbold
plus the Ninja wiki, and the Ninja list itself contains those same readings:
this is agreement of a compilation with its source, not independent
agreement.

No complete line reading is supported by two independent attributions. The
Voynich-script segment `oror sheey` is the only part of the page confirmed by
both ZL and S1.

### 5. Dictionary checks (two lookups only)

| Word | Dictionary result | Consequence |
|------|-------------------|-------------|
| `valde` | Latin adverb, attested: "very, very much, exceedingly"; "strongly, vigorously, intensely" (Wiktionary, citing Lewis & Short, Gaffiot) | Guy's re-identification is lexically possible; it does not show that the glyphs read valde |
| `valsch` | Middle Low German adjective "false, wrong"; also obsolete Dutch spelling of `vals`. No German entry (German has `falsch`) | ZL's string is an attested MLG/Dutch word, not a German form |

## Cautious verdict

- **Supported.** (a) `oror sheey` is the only Voynich-script segment on
  f116v (2 words, 9 glyph slots); everything else is Latin-script
  "Michitonese" (104 glyph slots). (b) On L3 the skeleton `so nim ... mich o`
  is the best-supported reading of the Latin-script words: `so` and `nim`
  each have four supporting readings and `mich`/`o` three to five. (c) The
  Latin word `valde` (Guy) is lexically attested, and `valsch` (ZL) is an
  attested Middle Low German/Dutch word.
- **Not supported.** No complete reading of any line is supported as a whole.
  For L0 and L2 no alternative has independent support: their apparent
  agreements are Stolfi plus the Ninja wiki, which reproduces Stolfi. For L1,
  `michiton oladabas multos ... portas` is the most repeated reading, but its
  two supports are Newbold and a wiki that lists Newbold; `nuchiton` has the
  same weakness against Stolfi. Neither is established.
- **Unresolved.** The L3 word between `nim` and `mich`: `gas` (S1, S2),
  `gaf` (ZL), `geismich` (S2), `geis` (Panofsky). The first two L3 words:
  `val8e/vbrey` (S1, S2) vs `valsch/vbren` (ZL) vs `valsen/ub ren` vs
  `pal8ch/ubven` vs `pals/pbrey`. No dictionary check was spent on them.
- The German reading of L3 ("so nimm ...") is the only interpretation with
  multi-source letter-level support, but the object of `nim` is exactly where
  the sources disagree. Panofsky's "goat's milk" depends on a supplied
  `l` and is not established.

## Limitations

- Only three sources, and S2 is a collective wiki that may copy S1 or ZL.
  Convergence counts are upper bounds on independence, not proof of it.
- No image was inspected. Every transcription is second-hand; this page is
  stained, wrinkled and has a hole near the upper-left corner, which is
  precisely why the readings diverge.
- ZL gives L0-L2 only as comment text, with `<...>` uncertainty markers and
  `*` for illegible characters; ZL is a transcription, not a published
  reading.
- Only two Wiktionary lookups were allowed. No Du Cange, Lexer or Middle High
  German dictionary was checked. Absence of an entry is not evidence of
  absence from 15th-century Latin/German.
- Other published readings (e.g. Palmer 2004, Petersen 2013, Pelling 2023,
  Huth 2026) exist in the project's earlier wave7 material but were
  deliberately not re-used here, to keep this retry within its two-source
  budget.
- Token boundaries and the division between "Voynich" and "Latin" script are
  interpretive on a page that mixes the two.

## Next test

Blind independent re-reading of f116v from the Beinecke IIIF scan by at least
two paleographers, with a pre-registered glyph inventory and no access to the
existing readings; then repeat the anchor analysis. Secondarily, check Guy's
and Zandbergen's 1460 German manuscript comparison, which is the only
paleographic argument offered for `valde`.

## Files

- `PRE-REGISTRATION.md` - rules fixed before the verdict
- `REPORT.md` - this report
- `src/extract_zl_f116v.py` - ZL block extraction and script marking
- `src/html2text.py` - HTML to text conversion
- `src/tabulate_readings.py` - anchor verification and convergence counts
- `data/zl-f116v-block.txt`, `data/zl-four-lines.txt`, `data/zl-tokens.csv`, `data/zl-summary.json`
- `data/sources.csv`, `data/readings.csv`, `data/anchors.csv`, `data/anchor-support.csv`, `data/readings-summary.json`
- `data/dictionary-notes.md`, `data/wiktionary-valde.*`, `data/wiktionary-valsch.*`
- `data/voynich-nu-f116v_tr.txt`, `data/voynich-ninja-710.html`, `data/voynich-ninja-710.txt`
