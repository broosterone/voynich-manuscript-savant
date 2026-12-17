# Usage ledger

| Time | Wave | Workstreams | Model | Agent calls | Tokens in | Tokens out |
|---|---|---|---|---|---|---|
| 2026-12-16 12:50 | wave1 | A1 B1 B2 C1 D1 E2 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 14:10 | wave2 | B6 C2 E1 E3 | subq/subq-savant-1.4 | 4 | pending | pending |
| 2026-12-16 14:38 | wave3 | A2 A3 B3 B5 C4 C5 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 15:10 | wave4 | A4 B4 B7 C6 D3 D4 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 16:08 | wave5 | B8 B9 C7 D2 D5 A5 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 17:10 | wave6 | X1 X2 X3 B10 D6 F0 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 17:55 | wave7 | G1 G2 G3 E4 P1 D7 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 18:50 | wave8 | T-audits D7 H1 H2 H3 A6 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 19:10 | wave9 | Q1 Q2 | subq/subq-savant-1.4 | 2 | pending | pending |
| 2026-12-16 20:10 | wave10 | Q38 Q41 Q57 Q24 MZ HMM | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 21:10 | wave11 | TH80 Q11 Q27 Q10 P17 P-poskey(failed) | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 22:10 | wave12 | poskey Q17 Q22 Q65 hist-nulls super-unicity | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 22:10 | wave13 | Q13 Q14 Q15 Q16 Q19 Q23 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 23:00 | wave14 | Q05 Q28 Q29 Q32 Q48 Q51 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-16 23:10 | wave15 | Q52 Q54 Q01 Q02 Q06 Q07 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 00:10 | wave16 | Q08 Q09 Q12 Q18 Q20 Q21(failed) | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 01:10 | wave17 | Q21 Q25 Q26 Q30 Q31 Q33 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 02:05 | wave18 | Q34 Q35 Q36 Q37 Q39 Q40 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 02:15 | wave19 | Q42 Q43 Q44 Q45 Q46 Q47 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 03:10 | wave20 | Q49 Q50 Q53 Q56 Q58 Q59 | subq/subq-savant-1.4 | 6 | pending | pending |
| 2026-12-17 03:20 | wave21 | Q60 Q61 Q62 Q63 Q64 Q69 | subq/subq-savant-1.4 | 6 | pending | pending |
- 2026-12-17 correction: SubQ console (account level) reports 666m tokens on 2026-12-16 and 320m on 2026-12-17, 9,920 requests. The runtime session counter (71.5m over the same days) is a normalized session aggregate and is not the account total. Report section 6 updated.
- 2026-12-17 07:52 exact console export: 2026-12-16 input 659,156,038 + output 7,172,123 = 666,328,161 tokens, 7,253 requests; 2026-12-17 input 332,106,419 + output 2,612,189 = 334,718,608 tokens, 2,715 requests. Project total: 1,001,046,769 tokens, 9,968 requests. CSV in synthesis/f2-report/data/subq-usage-console.csv.
- 2026-12-17 09:25 final console export: 2026-12-16 input 659,156,038 + output 7,172,123 = 666,328,161 tokens, 7,253 requests; 2026-12-17 input 414,427,141 + output 3,155,991 = 417,583,132 tokens, 3,336 requests. Project total: 1,083,911,293 tokens, 10,589 requests. CSV in synthesis/f2-report/data/subq-usage-console.csv.
