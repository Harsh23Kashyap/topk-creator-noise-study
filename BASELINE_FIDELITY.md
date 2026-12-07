# Baseline fidelity

Written before the baseline ran (2026-12-02). Results are appended under Verdict.

## Reported

Yao, Li, Nekipelov, Wang, Xu (arXiv 2302.01971v2), Section 4, the two PoA tables on Synthetic Dataset-1 (beta = 0.1 and beta = 0.5). Each cell is the worst PoA over 10 sampled instances, computed as brute-force max welfare over the exact minimum-welfare CCE from a linear program. Values for n = 2, 3, 4, 5:

- beta = 0.1: K=1 1.33, 1.54, 1.66, 1.72; K=2 1.28, 1.46, 1.56, 1.60; K=3 1.42, 1.47, 1.51; K=4 1.43, 1.42; K=5 1.42.
- beta = 0.5: K=1 1.33, 1.54, 1.66, 1.72; K=2 1.11, 1.24, 1.32, 1.34; K=3 1.08, 1.13, 1.18; K=4 1.05, 1.08; K=5 1.02.
- Bound column 1 + 1/c(beta, K): beta = 0.1: 2.00, 1.93, 1.89, 1.86, 1.84; beta = 0.5: 2.00, 1.77, 1.65, 1.57, 1.52.

The authors release no code, outputs or logs, so this is a fresh reimplementation, not a released-output replay.

## Ours

- Code: src/cce.py (NumPy and SciPy HiGHS linprog), written from Lemma 1, Theorem 1 and the appendix LP.
- m = 1000 users. The paper does not state m. Welfare and utilities are linear in cluster sizes, so PoA depends only on size proportions; m sets only the integer rounding.
- Cluster sizes: |X_1| = 500; the other n-1 sizes are a uniform random composition of 500 into positive integers (numpy default_rng(seed)). The paper says only "random"; its draws and seeds are not given.
- Tie-breaking in the top-K set: uniform, handled as expected creator utility (READ_COVERAGE open question 3).
- Choice probability proportional to exp(sigma / beta), the Lemma 1 form (READ_COVERAGE open question 2).
- Development slice: seeds 0 to 9 (10 instances per cell, the paper's count), every (n, K) cell with n = 2 to 5, K = 1 to n, beta in {0.1, 0.5}: 28 cells, 280 LPs.

## Tolerance

Stated before running. The baseline passes if all of the following hold:

1. n = 2, K = 1: PoA equals 4/3 to 3 decimals (deterministic: both clusters have size 500).
2. Every cell's worst PoA is below its bound 1 + 1/c(beta, K).
3. Ordering in K: for each (beta, n), worst PoA does not increase as K rises, allowing 0.02 slack per step (the paper's own beta = 0.1, n = 5 row rises from 1.42 to 1.42 and dips 1.43 to 1.42 within rounding).
4. Ordering in beta: for each (n, K) with K >= 2, worst PoA at beta = 0.5 is below worst PoA at beta = 0.1; K = 1 rows agree across beta to 3 decimals.
5. Level: each cell's worst PoA is within 0.10 of the reported value. Our instance draws differ from the paper's, so level agreement is the weakest of the five checks; up to 3 of 28 cells outside 0.10 is recorded as a discrepancy, not a failure, provided checks 1 to 4 hold.

## Verdict

Run on 2 Dec (actual local execution, results/baseline/poa_dev.json, progress.jsonl; run.log is empty because the script prints nothing). Scored on 5 Dec against the tolerance above, which was written first.

1. n = 2, K = 1: 1.3333 at both beta values. Pass.
2. 28 of 28 cells below the bound 1 + 1/c(beta, K). Pass.
3. Ordering in K: 0 of 20 steps rise by more than 0.02. Pass.
4. Ordering in beta: 10 of 10 K >= 2 cells lower at beta = 0.5; 4 of 4 K = 1 rows equal across beta to 3 decimals. Pass.
5. Level: 4 of 28 cells differ from the reported value by more than 0.10, one more than the 3 the tolerance allows. All 4 are at n = 5 and all are below the paper: beta = 0.1 K = 1 (1.540 vs 1.72), K = 2 (1.430 vs 1.60), K = 3 (1.379 vs 1.51), and beta = 0.5 K = 1 (1.540 vs 1.72). Median absolute difference over 28 cells: 0.021. Every n <= 4 cell is within 0.05.

Verdict: outside tolerance on level (check 5), within tolerance on the ordering and the bound (checks 1 to 4). The K = 1 cells involve no noise at all, so the n = 5 shortfall comes from the instance draws (our worst of 10 random compositions at n = 5, PoA 1.54, sits below our n = 4 worst, 1.62), not from the choice model. Decision: no level claim is made at n = 5. The extension compares two noise models on the same instances, so it does not depend on matching the paper's draws; its primary endpoint uses n = 4, where every cell is within 0.05 of the paper. n = 5 enters only as a secondary bound and ordering check.
