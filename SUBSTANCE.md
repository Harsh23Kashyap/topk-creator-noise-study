# Substance

## What an expert learns

On Synthetic Dataset-1 at n = 4, swapping the paper's Gumbel user noise for Gaussian noise of the same variance moves the exact CCE price of anarchy by only 0.00315 on average (95% interval [0.00227, 0.00403] over 10 instances), and no Gaussian cell out of 28 reaches the Theorem 1 bound, so on this dataset the Gumbel closed form is not what holds PoA below 1 + 1/c(beta, K).

## Strongest objection

Dataset-1 has binary relevance and at most 5 clusters, so every creator action is either fully relevant or irrelevant to a cluster. That is close to the regime where the noise family matters least, because the choice among shown items depends mostly on how many relevant items are shown, not on tail shape. The per-cell difference does grow with K at n = 5 (up to 0.0143 at beta = 0.5, K = 5), which hints that larger n, larger K or graded relevance (Dataset-2, MovieLens) could separate the two models. Those settings were not run, and variance matching is only one way to pick the Gaussian scale.

## Auditor verdict

Accept. All 10 claims in claims.json resolve to their evidence pointers, and the numbers recomputed from results/eval/poa_eval.json and results/extension-validation.json match the claim text (mean d 0.00315, 10 of 10 seeds above 0, primary Gumbel worst PoA 1.078 to 1.508, closest cell 1.341 against 1.765). The finding is a registered tie on one synthetic dataset with n up to 5, and the package says so in the claims, the site and the email; the objection above is the honest limit, not a reason to park it.
