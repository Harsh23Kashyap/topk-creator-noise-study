# Findings: Gaussian versus Gumbel user noise in the top-K recommendation game

Paper: Yao, Li, Nekipelov, Wang, Xu, "How Bad is Top-K Recommendation under Competing Content Creators?" (arXiv 2302.01971v2, ICML 2023). Theorem 1 bounds the price of anarchy (PoA) by 1 + 1/c(beta, K) when user choice has Gumbel noise. Its Open Question 1 asks about Gaussian noise. We measured PoA under both noise families at matched variance (Gaussian sd = beta pi / sqrt(6)) on the paper's Synthetic Dataset-1, with exact minimum-welfare coarse correlated equilibria from a linear program.

## Primary result

At n = 4, averaged over beta in {0.1, 0.5} and K in {2, 3, 4}, the paired difference d = PoA(Gaussian) minus PoA(Gumbel) has mean 0.00315 over 10 evaluation instances (seeds 100 to 109), sd 0.00123, 95% interval [0.00227, 0.00403]. The interval lies inside the registered equivalence margin of plus or minus 0.02, so the registered verdict is a tie. The mean is above 0 in 10 of 10 seeds (smallest 0.00036, largest 0.00463), so Gaussian noise gives a slightly higher PoA, by about 0.2% to 0.3% of the n = 4 PoA levels, but far less than the margin. Label: actual local execution; separately implemented local validation; clean rerun.

## Control

The control is the paper's own Gumbel model on the same instances, same K and same LP. Its worst PoA over the 10 seeds in the 6 primary cells runs from 1.08 (beta = 0.5, K = 4) to 1.51 (beta = 0.1, K = 2). The Gumbel PoA stays under the Theorem 1 bound in 280 of 280 cell and seed pairs.

## Secondary results

- Bound: 0 of 28 Gaussian cells have a worst PoA over 10 seeds at or above 1 + 1/c(beta, K). The closest Gaussian cell with K >= 2 is beta = 0.5, n = 5, K = 2: worst PoA 1.341 against a bound of 1.765.
- Ordering in K: under Gaussian noise, 0 of 20 K steps raise the worst PoA by more than 0.02.
- Ordering in beta: 10 of 10 cells with K >= 2 have a lower worst PoA at beta = 0.5 than at beta = 0.1; 4 of 4 K = 1 rows agree across beta to 3 decimals.
- Mechanism check: at K = 1 the noise plays no role, and the largest |d| over the 8 K = 1 cells is 3.8e-15, under the registered 1e-9.
- Per-cell mean d at n = 2, 3, 5 (descriptive, no test): it ranges from -0.0095 (beta = 0.5, n = 2, K = 2) to 0.0143 (beta = 0.5, n = 5, K = 5). At n = 5 it is largest at K = 5 under both beta values: from -0.0028 at K = 2 to 0.0090 at K = 5 for beta = 0.1, and from 0.0010 at K = 2 to 0.0143 at K = 5 for beta = 0.5.

## Baseline fidelity

No code or outputs are released, so the Gumbel baseline is a fresh reimplementation on development seeds 0 to 9. Checks 1 to 4 (n = 2, K = 1 equals 4/3; all 28 cells under the bound; K ordering; beta ordering) pass. Check 5 (each cell within 0.10 of the paper) fails: 4 of 28 cells are off by more than 0.10, one more than the 3 the tolerance allows. All 4 are at n = 5 and below the paper, for example beta = 0.1, K = 1 gives 1.540 against the reported 1.72. These K = 1 cells involve no noise, so the gap comes from instance draws (the paper gives neither seeds nor the user count m), not from the choice model. Every n <= 4 cell is within 0.05 of the paper, and the median absolute difference over 28 cells is 0.021.

## What failed

- The baseline level check at n = 5 (4 of 28 cells outside 0.10). No level claim is made at n = 5.
- Nothing in the evaluation failed: 28 of 28 cells ran, 560 of 560 PoA values are finite, and there was no amendment.

## Limits

- One synthetic dataset with binary relevance, n = 2 to 5, m = 1000 users, 10 instances per cell. Dataset-2, MovieLens and the Exp3 tables were not run.
- Variance matching is one choice of Gaussian scale. Other scalings (for example matching the gap between the top two choices) were not tried.
- The Gaussian expected maximum and probit shares come from numeric integration on a 40,001-point grid over plus or minus 12 sd. The validator did not rebuild the integrals or any LP independently; it recomputed the endpoint and every count from the raw output.
- No search for later work on Open Question 1 was done (quick depth). The paper mentions preliminary evidence of a bound below 2 under Gaussian noise without numbers; our result agrees with that remark and adds measured values on this dataset.
- A tie here means the Gumbel closed form is not what keeps PoA at these levels on Dataset-1. It is not a proof that Theorem 1 holds for Gaussian noise.

## Rerun

The sealed code was copied byte-identical into a fresh tree and run again with the same locked environment and an empty cache: 560 of 560 PoA values identical (maximum difference 0.0), same primary mean and verdict. Label: clean rerun.

## Unrun

- An independent spot check of one n = 3 cell (Gaussian integral and LP rebuilt without src/cce.py). Command once written, from the package root: .venv/bin/python validate/spot_check_lp.py (the script does not exist yet).
- n = 6 and above, Dataset-2, MovieLens and the Exp3 PoA tables: not in scope.
