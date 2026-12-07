# Gap: topk-creator-noise-study

## Demonstrated

Yao, Li, Nekipelov, Wang and Xu (arXiv 2302.01971v2, ICML 2023) prove that in the top-K recommendation game with creators paid in user engagement, the price of anarchy over coarse correlated equilibria is below 1 + 1/c(beta, K), which is under 2 (Theorem 1). The proof uses the Lemma 1 closed forms, which hold because user choice follows a random utility model with Gumbel noise of scale beta. On Synthetic Dataset-1 (n clusters, binary relevance, n = 2 to 5) the exact LP gives worst-case PoA over 10 instances between 1.02 and 1.72, falling as K and beta rise.

## Reproducible here

Yes, by reimplementation: no code or outputs are released. The Dataset-1 recipe, Lemma 1 and the CCE LP are enough to rebuild the table on a laptop in about 10 seconds for 280 LPs (actual local execution, development seeds 0 to 9). The paper does not state the user count m or the instance seeds, so cell levels at n = 5 can differ from the paper (see BASELINE_FIDELITY.md).

## Weakness

The paper's Conclusion names the Gumbel choice model as one of two load-bearing assumptions, and Open Question 1 asks about Gaussian noise. The authors mention preliminary empirical evidence of a bound below 2 there, with no numbers given in the paper. Whether the PoA values, and their ordering in K and beta, move when the noise family changes at matched variance is not reported.

## Prior work

Not searched (quick depth). The closest work met in the reading is the paper's own Open Question 1 remark on Gaussian noise, which reports no table. No later paper was checked.

## Outcomes

- Useful: a measured paired difference PoA(Gaussian) minus PoA(Gumbel) on the same instances, with a 95% interval, plus a check of every cell against the Gumbel bound and the K and beta orderings.
- Tie: the interval sits inside plus or minus 0.02, meaning the Gumbel closed form is not what keeps PoA where it is on this dataset.
- Failure of the idea: any Gaussian cell at or above 1 + 1/c(beta, K), or the ordering in K or beta reversing; either would show the bound does not carry over by variance matching.
- Inconclusive: an interval that crosses plus or minus 0.02.
