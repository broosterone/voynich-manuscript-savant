## ZL
sites 494 on 148 pages; family total [1263, 916, 793, 188]; shares [0.3997, 0.2899, 0.2509, 0.0595]; covered/clear chars 2050/1110

| pair (+ = first gains) | dLL |
|---|---:|
| kf- | 14.705 |
| kp- | 13.057 |
| kt- | 5.695 |
| pf+ | 1.436 |
| tp- | 0.73 |
| tf- | -0.501 |
decision: kf gainer f loser k dLL 14.705

- C1_placebo: {'n': 493, 'placebo_max': 4.03, 'placebo_pair': None, 'true_max': 14.65, 'true_pair': 'kf'}
- C2_permutation: {'ge': 0, 'n_perm': 999, 'observed': 14.705, 'p': 0.001}
- C4_hand3: {'dLL': 13.342, 'decision': 'kf', 'gainer': 'f', 'n': 263}
- C6_token_level: {'dLL': 17.282, 'decision': 'kf', 'gainer': 'f', 'n': 494}
- C5_margins: {'2': 'choose', '3': 'choose', '4.6': 'choose', '5': 'choose', '8': 'choose'}
- S16_label_permuted: {'abstain': 0, 'reps': 200, 'wrong': 200}

| scenario | correct | wrong | abstain | mean dLL of true pair | chosen |
|---|---:|---:|---:|---:|---|
| S0_null | 0 | 0 | 1000 | None | abstain:1000 |
| S13_two_gainer | 0 | 1000 | 0 | None | p>k:990, p>t:10 |
| S14_family_gain | 0 | 0 | 1000 | None | abstain:1000 |
| S_fgains_k | 1000 | 0 | 0 | 276.4427617329291 | f>k:1000 |
| S_fgains_p | 1000 | 0 | 0 | 212.9051152433849 | f>p:1000 |
| S_fgains_t | 1000 | 0 | 0 | 228.7975467614804 | f>t:1000 |
| S_kgains_f | 1000 | 0 | 0 | 241.40992438510136 | k>f:1000 |
| S_kgains_p | 1000 | 0 | 0 | 315.15806854782915 | k>p:1000 |
| S_kgains_t | 1000 | 0 | 0 | 330.88733415283724 | k>t:1000 |
| S_pgains_f | 1000 | 0 | 0 | 253.80694538737734 | p>f:1000 |
| S_pgains_k | 1000 | 0 | 0 | 405.85750900807534 | p>k:1000 |
| S_pgains_t | 1000 | 0 | 0 | 354.4805928898398 | p>t:1000 |
| S_tgains_f | 1000 | 0 | 0 | 255.80417993479358 | t>f:1000 |
| S_tgains_k | 1000 | 0 | 0 | 404.20735848501903 | t>k:1000 |
| S_tgains_p | 1000 | 0 | 0 | 336.7379205204686 | t>p:1000 |

Grid (descriptive, 300 reps): odds -> correct/300 for each directed pair

| pair | 2 | 3 | 5 |
|---|---|---|---|
| fgains_k | 300 | 300 | 300 |
| fgains_p | 300 | 300 | 300 |
| fgains_t | 300 | 300 | 300 |
| kgains_f | 300 | 300 | 300 |
| kgains_p | 300 | 300 | 300 |
| kgains_t | 300 | 300 | 300 |
| pgains_f | 300 | 300 | 300 |
| pgains_k | 300 | 300 | 300 |
| pgains_t | 300 | 300 | 300 |
| tgains_f | 300 | 300 | 300 |
| tgains_k | 300 | 300 | 300 |
| tgains_p | 300 | 300 | 300 |

## IT
sites 524 on 155 pages; family total [1315, 973, 794, 195]; shares [0.4013, 0.2969, 0.2423, 0.0595]; covered/clear chars 2160/1117

| pair (+ = first gains) | dLL |
|---|---:|
| kf- | 14.67 |
| kp- | 13.462 |
| kt- | 5.0 |
| tp- | 1.219 |
| tf- | 0.602 |
| pf+ | 0.264 |
decision: kf gainer f loser k dLL 14.67

- C1_placebo: {'n': 523, 'placebo_max': 0.388, 'placebo_pair': None, 'true_max': 14.617, 'true_pair': 'kf'}
- C2_permutation: {'ge': 0, 'n_perm': 999, 'observed': 14.67, 'p': 0.001}
- C4_hand3: {'dLL': 15.688, 'decision': 'kf', 'gainer': 'f', 'n': 270}
- C6_token_level: {'dLL': 16.652, 'decision': 'kf', 'gainer': 'f', 'n': 524}
- C5_margins: {'2': 'choose', '3': 'choose', '4.6': 'choose', '5': 'choose', '8': 'choose'}
- S16_label_permuted: {'abstain': 0, 'reps': 200, 'wrong': 200}

| scenario | correct | wrong | abstain | mean dLL of true pair | chosen |
|---|---:|---:|---:|---:|---|
| S0_null | 0 | 2 | 998 | None | abstain:998, p>t:1, t>k:1 |
| S13_two_gainer | 0 | 1000 | 0 | None | p>k:992, p>t:8 |
| S14_family_gain | 0 | 0 | 1000 | None | abstain:1000 |
| S_fgains_k | 1000 | 0 | 0 | 289.5946671788756 | f>k:1000 |
| S_fgains_p | 1000 | 0 | 0 | 216.64937067180122 | f>p:1000 |
| S_fgains_t | 1000 | 0 | 0 | 241.05343442130103 | f>t:1000 |
| S_kgains_f | 1000 | 0 | 0 | 248.06788662405683 | k>f:1000 |
| S_kgains_p | 1000 | 0 | 0 | 322.4567385247612 | k>p:1000 |
| S_kgains_t | 1000 | 0 | 0 | 344.1495695530397 | k>t:1000 |
| S_pgains_f | 1000 | 0 | 0 | 262.022008786901 | p>f:1000 |
| S_pgains_k | 1000 | 0 | 0 | 419.51551421905765 | p>k:1000 |
| S_pgains_t | 1000 | 0 | 0 | 368.8547413162027 | p>t:1000 |
| S_tgains_f | 1000 | 0 | 0 | 264.46762001568766 | t>f:1000 |
| S_tgains_k | 1000 | 0 | 0 | 416.05115502088046 | t>k:1000 |
| S_tgains_p | 1000 | 0 | 0 | 342.9807638597984 | t>p:1000 |

Grid (descriptive, 300 reps): odds -> correct/300 for each directed pair

| pair | 2 | 3 | 5 |
|---|---|---|---|
| fgains_k | 300 | 300 | 300 |
| fgains_p | 300 | 300 | 300 |
| fgains_t | 300 | 300 | 300 |
| kgains_f | 300 | 300 | 300 |
| kgains_p | 300 | 300 | 300 |
| kgains_t | 300 | 300 | 300 |
| pgains_f | 300 | 300 | 300 |
| pgains_k | 300 | 300 | 300 |
| pgains_t | 300 | 300 | 300 |
| tgains_f | 300 | 300 | 300 |
| tgains_k | 300 | 300 | 300 |
| tgains_p | 300 | 300 | 300 |

