# Top-K recommendation under Gumbel and Gaussian user noise

[Open the interactive study](https://harsh23kashyap.github.io/topk-creator-noise-study/)

This package reproduces and extends one result from Yao, Li, Nekipelov, Wang and Xu, "How Bad is Top-K Recommendation under Competing Content Creators?" (ICML 2023, arXiv 2302.01971v2). The paper bounds the price of anarchy (PoA) of the creator competition game by 1 + 1/c(beta, K) when users choose among the top K items with Gumbel noise (Theorem 1). Its Open Question 1 asks about other noise, such as Gaussian.

## Question

On the paper's Synthetic Dataset-1, does Gaussian user noise at the same variance (sd = beta pi / sqrt(6)) change the exact minimum-welfare coarse correlated equilibrium (CCE) PoA compared with Gumbel noise?

## Finding

At n = 4 creators, averaged over beta in {0.1, 0.5} and K in {2, 3, 4}, PoA(Gaussian) minus PoA(Gumbel) has mean 0.00315 over 10 evaluation instances, 95% interval [0.00227, 0.00403]. That is inside the registered equivalence margin of plus or minus 0.02, so the registered verdict is a tie. The control is the paper's Gumbel model on the same instances: its PoA stays under the Theorem 1 bound in 280 of 280 cell and seed pairs, and 0 of 28 Gaussian cells reach the bound. A tie on this dataset is not a proof of a Gaussian bound.

## What was done

- Reproduced: the Gumbel PoA tables for Dataset-1 (n = 2 to 5, K = 1 to n, beta = 0.1 and 0.5) from a fresh reimplementation, since no code was released. Ordering and bound checks pass; 4 of 28 cells, all at n = 5, sit more than 0.10 below the reported values (BASELINE_FIDELITY.md).
- Extended and measured: the same game and LP under Gaussian noise, with the protocol sealed before the evaluation run (PROTOCOL.md, results/freeze.json).
- Site: website/ shows each cell as a paired seed strip on a ruler from PoA 1 to the bound, and exports a cell as JSON that website/tools/check_export.py can check.

## Install and run

Python 3.12 and uv 0.11 or later. The runners import prt.integrity from the prt toolkit at ../../toolkit.

    uv sync --frozen
    .venv/bin/python -m pytest -q tests
    PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
    python3 -B validate/validate_eval.py
    PYTHONPATH=../../toolkit .venv/bin/python -B scripts/run_eval.py

scripts/run_eval.py refuses to overwrite results/eval/poa_eval.json, so a rerun goes into a copied tree (see HANDOFF.md). Site:

    cd website && npm ci && npm run build && npm run check && npm run preview

## Evidence labels

- actual local execution: the baseline, power check and evaluation runs.
- separately implemented local validation: validate/validate_eval.py, 22 of 22 checks and 8 of 8 corruption tests.
- clean rerun: 560 of 560 PoA values identical.
- locally QA checked: the site, 39 of 39 QA checks.
- unrun: an independent rebuild of one n = 3 cell; Dataset-2, MovieLens and the Exp3 tables; n = 6 and above.
- awaiting deployment: the site is built locally and not hosted.

## Limits

- One synthetic dataset with binary relevance, n = 2 to 5, m = 1000 users, 10 instances per cell.
- Variance matching is one choice of Gaussian scale.
- The Gaussian integrals use a 40,001-point grid over plus or minus 12 sd; the validator recomputed the endpoint and counts from the raw output but did not rebuild the LP or the integrals.
- The n = 5 baseline levels differ from the paper because of instance draws (the paper gives no seeds or user count), so no level claim is made at n = 5.

## Licenses and credits

Our code is MIT licensed (LICENSE). Dependencies and the paper are listed in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This is an independent study written with AI assistance. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
