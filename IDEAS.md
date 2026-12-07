# Ideas: topk-creator-noise-study

## Candidates

1. Gaussian noise at matched variance (probit choice, sd = beta pi / sqrt(6)): recompute exact PoA on the same Dataset-1 instances and compare cell by cell with Gumbel. Cost: one numeric integral per (r, q) pair, then the same LP. Chosen.
2. Exposure-weighted payment mixed with engagement (the paper's Open Question 2): pay creators lambda times exposure plus (1 - lambda) times engagement and trace PoA in lambda. Needs a new utility definition and a choice of lambda grid; more design freedom than a 20-minute stage can pin down.
3. PoA growth in n: extend the exact LP past n = 5. The LP has n^n variables, so n = 6 is 46,656 variables and 36 deviation constraints; feasible, but it extends the paper's own direction rather than testing an assumption.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the chosen paper itself (arXiv 2302.01971v2), whose Open Question 1 says Gaussian noise gives preliminary evidence of a bound below 2 without reporting values. Candidate 1 therefore may overlap with unpublished work by the authors.

## Chosen hypothesis

Mechanism: Gumbel noise gives welfare beta log(r e^(1/beta) + q) and softmax shares, which is what Theorem 1 uses. Gaussian noise of the same variance has thinner tails, so an extra irrelevant item shown adds less to the expected maximum and takes a different share. If the bound depends on the Gumbel form only through its variance, PoA should barely move.

Hypothesis: on Dataset-1 at n = 4, the mean paired difference d = PoA(Gaussian) minus PoA(Gumbel), averaged over beta in {0.1, 0.5} and K in {2, 3, 4}, lies within plus or minus 0.02 (tie), every Gaussian cell stays below the Gumbel bound, and K = 1 gives d = 0 exactly.

Outcomes that can be told apart: tie (95% interval inside plus or minus 0.02), Gaussian higher (interval above 0.02), Gaussian lower (interval below minus 0.02), inconclusive (interval crosses a margin edge). A bound violation or ordering reversal is reported separately as a counterexample.
