# H1 results summary

R = 200 replicates; seed 20261216; 99 permutations per generated replicate, 999 for observed texts.

## ZL

| statistic | observed | generator | mean | 95% interval | diff | verdict |
|---|---|---|---|---|---|---|
| register V | 0.1127 | cut | 0.0171 | [0.0132, 0.0212] | -0.0956 | UNDER-EXPLAINED |
| register V | 0.1127 | over | 0.0260 | [0.0217, 0.0304] | -0.0867 | UNDER-EXPLAINED |
| register V | 0.1127 | len | 0.0172 | [0.0137, 0.0211] | -0.0955 | UNDER-EXPLAINED |
| register V | 0.1127 | uni | 0.0164 | [0.0130, 0.0197] | -0.0963 | UNDER-EXPLAINED |
| register NMI | 0.0117 | cut | 0.0003 | [0.0002, 0.0004] | -0.0115 | - |
| register NMI | 0.0117 | over | 0.0006 | [0.0004, 0.0009] | -0.0111 | - |
| register NMI | 0.0117 | len | 0.0004 | [0.0002, 0.0006] | -0.0114 | - |
| register NMI | 0.0117 | uni | 0.0003 | [0.0002, 0.0004] | -0.0115 | - |
| last-vs-middle V | 0.2276 | cut | 0.0205 | [0.0127, 0.0293] | -0.2071 | - |
| last-vs-middle V | 0.2276 | over | 0.0528 | [0.0419, 0.0647] | -0.1748 | - |
| last-vs-middle V | 0.2276 | len | 0.0216 | [0.0121, 0.0313] | -0.2060 | - |
| last-vs-middle V | 0.2276 | uni | 0.0190 | [0.0113, 0.0271] | -0.2086 | - |
| pos NMI (3 cl.) | 0.0106 | cut | 0.0001 | [0.0001, 0.0002] | -0.0105 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0106 | over | 0.0005 | [0.0004, 0.0007] | -0.0101 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0106 | len | 0.0002 | [0.0001, 0.0003] | -0.0104 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0106 | uni | 0.0001 | [0.0001, 0.0002] | -0.0105 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1862 | cut | -0.0021 | [-0.0033, -0.0008] | -0.1883 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1862 | over | -0.0019 | [-0.0030, -0.0007] | -0.1880 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1862 | len | -0.0027 | [-0.0041, -0.0010] | -0.1888 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1862 | uni | -0.0019 | [-0.0030, -0.0008] | -0.1881 | UNDER-EXPLAINED |
| h2 (bits) | 2.2047 | cut | 2.2025 | [2.1928, 2.2122] | -0.0021 | REPRODUCED |
| h2 (bits) | 2.2047 | over | 2.2022 | [2.1936, 2.2124] | -0.0024 | REPRODUCED |
| h2 (bits) | 2.2047 | len | 2.9124 | [2.9043, 2.9209] | +0.7077 | OVERSHOOT |
| h2 (bits) | 2.2047 | uni | 2.2030 | [2.1939, 2.2126] | -0.0016 | REPRODUCED |

| suffix | observed OR | cut | over | len | uni |
|---|---|---|---|---|---|
| edy | 0.42 | 1.02 | 1.26 | 1.05 | 1.00 |
| dy | 1.60 | 1.01 | 1.11 | 1.03 | 1.01 |
| aiin | 0.87 | 1.02 | 1.22 | 1.07 | 0.99 |
| ey | 0.28 | 1.01 | 1.11 | 1.02 | 1.00 |
| ol | 0.42 | 0.98 | 0.86 | 1.02 | 1.00 |
| ar | 0.67 | 0.99 | 0.87 | 1.01 | 1.00 |
| al | 1.09 | 1.00 | 0.88 | 1.00 | 1.01 |
| or | 0.51 | 0.99 | 0.87 | 1.01 | 1.01 |
| in | 0.82 | 1.01 | 1.10 | 1.04 | 0.99 |
| other | 2.87 | 0.99 | 0.85 | 0.97 | 1.01 |

Spearman rho of log ORs (generated mean vs observed):
- cut: rho = -0.091 (NOT)
- over: rho = -0.200 (NOT)
- len: rho = -0.236 (NOT)
- uni: rho = +0.285 (NOT)

Mean word length by position (observed / generated cut): first 5.44, second 4.99, middle 4.95, penultimate 4.94, last 4.74

### Robustness

| run | register V | pos NMI | S_dep | h2 | words/line |
|---|---|---|---|---|---|
| cut_glyph_width | 0.0182 | 0.0002 | -0.0024 | 2.2033 | 7.40 |
| cut_iid_widths | 0.0171 | 0.0001 | -0.0021 | 2.2023 | 8.19 |
| cut_register_no_end | 0.0184 [0.0149,0.0226] | | | |

Validation: unigram TV (1M draws) = 0.0236 (top-100 types: 0.0027); SYN-LINK positive control S_dep = 0.8937 [0.8781, 0.9054].

## IT

| statistic | observed | generator | mean | 95% interval | diff | verdict |
|---|---|---|---|---|---|---|
| register V | 0.1214 | cut | 0.0172 | [0.0138, 0.0211] | -0.1042 | UNDER-EXPLAINED |
| register V | 0.1214 | over | 0.0252 | [0.0205, 0.0296] | -0.0962 | UNDER-EXPLAINED |
| register V | 0.1214 | len | 0.0173 | [0.0136, 0.0220] | -0.1041 | UNDER-EXPLAINED |
| register V | 0.1214 | uni | 0.0165 | [0.0132, 0.0202] | -0.1049 | UNDER-EXPLAINED |
| register NMI | 0.0134 | cut | 0.0003 | [0.0002, 0.0004] | -0.0131 | - |
| register NMI | 0.0134 | over | 0.0006 | [0.0004, 0.0008] | -0.0128 | - |
| register NMI | 0.0134 | len | 0.0004 | [0.0002, 0.0006] | -0.0130 | - |
| register NMI | 0.0134 | uni | 0.0003 | [0.0002, 0.0004] | -0.0131 | - |
| last-vs-middle V | 0.2489 | cut | 0.0209 | [0.0112, 0.0318] | -0.2280 | - |
| last-vs-middle V | 0.2489 | over | 0.0507 | [0.0375, 0.0634] | -0.1982 | - |
| last-vs-middle V | 0.2489 | len | 0.0214 | [0.0122, 0.0339] | -0.2275 | - |
| last-vs-middle V | 0.2489 | uni | 0.0200 | [0.0112, 0.0293] | -0.2289 | - |
| pos NMI (3 cl.) | 0.0119 | cut | 0.0001 | [0.0001, 0.0002] | -0.0117 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0119 | over | 0.0005 | [0.0003, 0.0007] | -0.0114 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0119 | len | 0.0002 | [0.0001, 0.0004] | -0.0117 | UNDER-EXPLAINED |
| pos NMI (3 cl.) | 0.0119 | uni | 0.0001 | [0.0001, 0.0002] | -0.0117 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1698 | cut | -0.0019 | [-0.0033, -0.0004] | -0.1717 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1698 | over | -0.0016 | [-0.0026, -0.0003] | -0.1714 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1698 | len | -0.0016 | [-0.0030, -0.0002] | -0.1715 | UNDER-EXPLAINED |
| S_dep (bits) | 0.1698 | uni | -0.0018 | [-0.0029, -0.0006] | -0.1716 | UNDER-EXPLAINED |
| h2 (bits) | 2.2152 | cut | 2.2131 | [2.2034, 2.2231] | -0.0021 | REPRODUCED |
| h2 (bits) | 2.2152 | over | 2.2130 | [2.2033, 2.2225] | -0.0022 | REPRODUCED |
| h2 (bits) | 2.2152 | len | 2.9057 | [2.8974, 2.9141] | +0.6905 | OVERSHOOT |
| h2 (bits) | 2.2152 | uni | 2.2136 | [2.2045, 2.2229] | -0.0017 | REPRODUCED |

| suffix | observed OR | cut | over | len | uni |
|---|---|---|---|---|---|
| edy | 0.40 | 1.03 | 1.24 | 1.04 | 1.00 |
| dy | 1.55 | 1.01 | 1.10 | 1.02 | 1.00 |
| aiin | 0.83 | 1.02 | 1.21 | 1.04 | 1.00 |
| ey | 0.26 | 1.02 | 1.10 | 1.03 | 1.00 |
| ol | 0.40 | 0.98 | 0.84 | 1.00 | 1.01 |
| ar | 0.66 | 0.99 | 0.85 | 1.00 | 1.01 |
| al | 1.07 | 0.99 | 0.87 | 1.01 | 1.01 |
| or | 0.46 | 0.99 | 0.86 | 1.00 | 1.00 |
| in | 0.81 | 1.02 | 1.08 | 1.02 | 1.00 |
| other | 3.23 | 0.98 | 0.90 | 0.98 | 1.00 |

Spearman rho of log ORs (generated mean vs observed):
- cut: rho = -0.261 (NOT)
- over: rho = +0.030 (NOT)
- len: rho = -0.309 (NOT)
- uni: rho = +0.018 (NOT)

Mean word length by position (observed / generated cut): first 5.51, second 5.06, middle 5.06, penultimate 5.02, last 4.70

### Robustness

| run | register V | pos NMI | S_dep | h2 | words/line |
|---|---|---|---|---|---|
| cut_glyph_width | 0.0184 | 0.0002 | -0.0021 | 2.2137 | 7.26 |
| cut_iid_widths | 0.0172 | 0.0001 | -0.0018 | 2.2137 | 7.99 |
| cut_register_no_end | 0.0183 [0.0141,0.0222] | | | |

Validation: unigram TV (1M draws) = 0.0236 (top-100 types: 0.0025); SYN-LINK positive control S_dep = 0.8993 [0.8929, 0.9080].
