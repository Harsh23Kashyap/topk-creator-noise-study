# Protocol: topk-creator-noise-study

## Status at registration

UNRUN; locally frozen on 2026-12-05. Sealed files are listed in results/freeze.json. Evaluation seeds 100 to 109 have never been generated or scored (results/exposure-ledger.md).

## Question

Does the price of anarchy of the top-K recommendation game (arXiv 2302.01971v2, Theorem 1) change when the Gumbel user-choice noise is replaced by Gaussian noise of the same variance, on the paper's Synthetic Dataset-1?

## Hypothesis

Gumbel noise yields the Lemma 1 forms (welfare beta log(r e^(1/beta) + q), softmax shares) that Theorem 1 uses. Gaussian noise with sd = beta pi / sqrt(6) has the same variance and thinner tails, so an irrelevant item shown adds less to the expected maximum. If PoA depends on the noise mainly through its scale, then at n = 4 the mean paired difference d = PoA(Gaussian) minus PoA(Gumbel), averaged over beta in {0.1, 0.5} and K in {2, 3, 4}, lies within plus or minus 0.02. Development slice (seeds 0 to 9) gave mean d = 0.0034, sd 0.0013 over 10 seeds, so the registered expectation is a tie.

Mechanism check: at K = 1 only one creator is shown, noise plays no role, and d must be 0 to 1e-9 in every K = 1 cell. On the development slice (beta = 0.1, n = 4, 10 seeds) the largest K = 1 difference was 1.8e-15.

## Data

Synthetic Dataset-1 from the paper: n user clusters, m = 1000 users, |X_1| = 500, the other n - 1 sizes a uniform random composition of 500 into positive integers drawn with numpy default_rng(seed). Each creator has n actions; action j scores 1 on cluster j and 0 elsewhere. Generated in src/cce.py; nothing is downloaded. At n = 2 the sizes are 500 and 500 for every seed.

## Evaluation cohort

Seeds 100 to 109 (10 instances), every (beta, n, K) cell with beta in {0.1, 0.5}, n = 2 to 5, K = 1 to n: 28 cells, 560 LPs. Fixed now. Development slice used before the seal: seeds 0 to 9 only.

The primary endpoint alone clears the precision floor (95% half-width at most 0.005) with 3 seeds at the development sd (half-width 0.0031 at 3, 0.0113 at 2). 10 is used because the secondary checks reuse the paper's statistic, the worst case over 10 instances, and the full run costs a few minutes.

## Methods

- src/cce.py: Gumbel model from Lemma 1; Gaussian model by numeric integration on a 40,001-point grid over plus or minus 12 sd, giving the expected maximum minus the single-draw noise mean (0) and the probit choice shares; uniform tie-breaking inside the top K handled as expected creator utility; max welfare by brute force over n^n pure profiles; minimum-welfare CCE by scipy HiGHS linprog over n^n variables with n x n deviation constraints.
- scripts/run_eval.py: checks the seal, writes results/eval/poa_eval.json with exclusive create, appends results/eval/progress.jsonl, computes the primary endpoint and verdict.
- Run command: cd toolkit && python3 -m prt heavy -- <pkg>/.venv/bin/python <pkg>/scripts/run_eval.py

## Control

Gumbel noise of scale beta on the same instance, same K, same LP: the paper's own model. Both models see the same cluster sizes, so the comparison is paired per seed.

## Primary endpoint

Mean over the 10 evaluation seeds of d_s, where d_s is the average over the 6 cells (beta in {0.1, 0.5}, K in {2, 3, 4}, n = 4) of PoA(Gaussian) minus PoA(Gumbel). Numerical target: 95% interval inside (-0.02, 0.02).

## Analysis plan

- Independent unit: the instance seed. The 6 cells within a seed share cluster sizes, so they are averaged into one d_s per seed before any inference.
- Interval: mean d_s plus or minus t(0.975, 9) = 2.262 times sd / sqrt(10).
- Equivalence margin for a tie: 0.02 in PoA, about 1.5% of the n = 4 PoA levels (1.07 to 1.52).
- Minimum detectable effect: with the development sd 0.0013, the half-width at 10 seeds is about 0.0009, so any shift of 0.002 or more is resolved; the margin 0.02 is the decision line.
- Discordant-pair floor: not applicable (continuous paired outcome, no binary pairs).
- Verdicts: tie (interval inside the margin), Gaussian higher PoA (lower end above 0.02), Gaussian lower PoA (upper end below -0.02), inconclusive (interval crosses a margin edge).
- Seeds: 100 to 109 for instances. The LP and the integration are deterministic; no other randomness.

## Secondary measures

1. Bound check: count of Gaussian cells, out of 28, whose worst PoA over 10 seeds is at or above 1 + 1/c(beta, K). Any count above 0 is reported as a counterexample to carrying Theorem 1 over by variance matching.
2. Ordering in K and in beta under Gaussian noise, scored with the same rules as checks 3 and 4 in BASELINE_FIDELITY.md (0.02 slack per K step; beta = 0.5 below beta = 0.1 for K >= 2).
3. Per-cell mean d at n = 2, 3, 5, reported descriptively with no test.
4. Mechanism check: largest absolute d over all K = 1 cells.

## Costs

CPU only, one laptop core, a few minutes for 560 LPs (n = 5 cells dominate). No downloads, no GPU, no paid service.

## Rerun tolerance

A clean rerun must reproduce every PoA to 1e-6 absolute (deterministic solver and grid). The primary mean d must match to 1e-6.

## Failure handling

- If the runner refuses (seal changed or output exists), stop; corrections go in AMENDMENT-1.md with a new run directory, never by editing sealed files.
- If an LP fails, the runner raises and the partial progress.jsonl is kept with its log; the failure is reported, the cell is not dropped silently.
- If the K = 1 mechanism check exceeds 1e-9, the Gaussian implementation is treated as faulty and the primary endpoint is not reported as a finding.

## Validation scope

Validation (a different agent, from raw poa_eval.json and this protocol) recomputes the primary endpoint, the interval, the verdict and the bound and ordering counts without importing src/cce.py or scripts/run_eval.py. It does not recheck the Gaussian integrals or the LP itself beyond the K = 1 check and spot LPs it chooses to rebuild independently.

## Unrun

- The evaluation: cd <workspace>/toolkit && python3 -m prt heavy -- ./.venv/bin/python ./scripts/run_eval.py
- n = 6 and above, Dataset-2, MovieLens and the Exp3 PotA tables: not in scope.
