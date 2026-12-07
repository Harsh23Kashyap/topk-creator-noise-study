# Claims

Every sentence and number planned for the site or the email. Evidence paths are relative to the package root; JSON pointers follow the #.

## C1 (actual local execution)

At n = 4, averaged over beta in {0.1, 0.5} and K in {2, 3, 4}, PoA(Gaussian) minus PoA(Gumbel) has mean 0.00315 over 10 instances, 95% interval [0.00227, 0.00403], inside the registered margin of plus or minus 0.02: a tie.

Evidence: results/eval/poa_eval.json#/primary/mean_d, results/eval/poa_eval.json#/primary/ci95, results/eval/poa_eval.json#/primary/verdict, results/extension-validation.json#/recomputed/primary

Display values: 4, 0.1, 0.5, 2, 3, 4, 0.00315, 10, 0.00227, 0.00403, 0.02

## C2 (separately implemented local validation)

The paired difference is above 0 in 10 of 10 seeds, from 0.00036 to 0.00463, with sd 0.00123.

Evidence: results/eval/poa_eval.json#/primary/per_seed_d, results/eval/poa_eval.json#/primary/sd_d

Display values: 0, 10, 10, 0.00036, 0.00463, 0.00123

## C3 (actual local execution)

Under the paper's Gumbel model on the same instances, the worst PoA over 10 seeds in the 6 primary cells runs from 1.08 to 1.51, and Gumbel PoA stays under the Theorem 1 bound in 280 of 280 cell and seed pairs.

Evidence: results/eval/poa_eval.json#/rows, results/extension-validation.json#/checks/9

Display values: 10, 6, 1.08, 1.51, 1, 280, 280

## C4 (separately implemented local validation)

0 of 28 Gaussian cells have a worst PoA at or above 1 + 1/c(beta, K); the closest cell with K >= 2 (beta = 0.5, n = 5, K = 2) reaches 1.341 against a bound of 1.765.

Evidence: results/extension-validation.json#/recomputed/secondary/bound_hits, results/eval/poa_eval.json#/rows/24

Display values: 0, 28, 1, 1, 2, 0.5, 5, 2, 1.341, 1.765

## C5 (separately implemented local validation)

Under Gaussian noise, 0 of 20 K steps raise the worst PoA by more than 0.02, and 10 of 10 cells with K >= 2 are lower at beta = 0.5 than at beta = 0.1.

Evidence: results/extension-validation.json#/recomputed/secondary/k_order_rises, results/extension-validation.json#/recomputed/secondary/beta_order_lower

Display values: 0, 20, 0.02, 10, 10, 2, 0.5, 0.1

## C6 (separately implemented local validation)

At K = 1, where noise plays no role, the largest difference over 8 cells is 3.8e-15, under the registered 1e-9.

Evidence: results/extension-validation.json#/recomputed/secondary/k1_max_abs_d

Display values: 1, 8, 3.8e-15, 1e-9

## C7 (actual local execution)

Per-cell mean difference at n = 2, 3 and 5 ranges from -0.0095 (beta = 0.5, n = 2, K = 2) to 0.0143 (beta = 0.5, n = 5, K = 5).

Evidence: results/extension-validation.json#/recomputed/secondary/per_cell_mean_d_n235

Display values: 2, 3, 5, -0.0095, 0.5, 2, 2, 0.0143, 0.5, 5, 5

## C8 (actual local execution)

Our Gumbel reimplementation matches the paper's ordering and bound checks, but 4 of 28 cells, all at n = 5, sit more than 0.10 below the reported values (for example 1.540 against 1.72 at beta = 0.1, K = 1); every n <= 4 cell is within 0.05.

Evidence: BASELINE_FIDELITY.md, results/baseline/poa_dev.json

Display values: 4, 28, 5, 0.10, 1.540, 1.72, 0.1, 1, 4, 0.05

## C9 (clean rerun)

A clean rerun of the sealed code reproduced 560 of 560 PoA values with maximum difference 0.0.

Evidence: results/rerun.json#/values_compared, results/rerun.json#/max_abs_poa_difference

Display values: 560, 560, 0.0

## C10 (unrun)

Not run: an independent rebuild of the Gaussian integral and LP for one n = 3 cell, n = 6 and above, Dataset-2, MovieLens and the Exp3 tables.

Evidence: PROTOCOL.md, results/extension-validation.json

Display values: 3, 6, 2, 3

