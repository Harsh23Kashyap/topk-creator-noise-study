# Exposure ledger: topk-creator-noise-study

What each seed range has been looked at, and by which script, before the seal.

| Seeds | Used by | Date | What was seen |
|---|---|---|---|
| 0 to 9 | scripts/baseline.py | 2026-12-02 | Gumbel PoA in all 28 (beta, n, K) cells, n = 2 to 5 |
| 0 to 9 | scripts/power_check.py | 2026-12-05 | Gaussian minus Gumbel PoA at n = 4, beta in {0.1, 0.5}, K in {1, 2, 3, 4} |
| 100 to 109 | none | | Never generated or scored. Reserved for scripts/run_eval.py after the seal |

No Gaussian result for n = 2, 3 or 5 has been computed on any seed.
