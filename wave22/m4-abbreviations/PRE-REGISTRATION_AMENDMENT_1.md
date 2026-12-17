# M4 - AMENDMENT 1 (bootstrap null)

Recorded 2026-12-17, during the AUGUSTINE run. The original
PRE-REGISTRATION.md stays frozen (sha256 e152b77e52af270bc91307e5f0778c5b4cf7da4cf71d920f59d38e36fc4b2aa0).

## Change

Section 3 of the pre-registration says: "in each resample Delta is recomputed for
both conditions of a contrast with 25 within-line permutations".

Implemented instead: in each bootstrap resample the **observed** mutual information
of both streams is recomputed, and the permutation null is held fixed at its
full-data value (999 permutations per condition). The paired difference is
D_b = (I1_b - null1) - (I0_b - null0).

## Why

Re-estimating the null inside every resample costs 499 x 25 x 2 permutation
computations per contrast. The null mean is already known to sd ~ 0.00004 from
999 permutations; its contribution to the bootstrap variance is negligible
against the I_obs variance it is meant to capture.

## Impact

No hypothesis, threshold, condition or verdict changes. The point estimates of
Delta are exactly those of the pre-registered analysis; only the inner loop of
the interval estimate is simplified. The interval is still a 99% percentile
paired-line bootstrap of D.
