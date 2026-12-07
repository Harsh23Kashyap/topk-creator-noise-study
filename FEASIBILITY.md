# Feasibility: topk-creator-noise-study

## Tools

- Python 3.12.13 (uv-managed virtual environment at .venv)
- uv 0.11.31 (Homebrew build)
- numpy 2.2.6, scipy 1.15.3 (HiGHS linprog), pytest 8.4.1

## Install commands used

    cd topk-creator-noise-study
    uv lock
    uv sync

uv.lock sha256: 4e55d6dd80da46bd712bc51583e35cf60aa3cc52ad9577161112e8dd6bd158fd. Copies of uv.lock and pyproject.toml sit in environment/.

## Inputs

No dataset is downloaded. Dataset-1 is generated from its recipe in the paper (arXiv 2302.01971v2, PDF sha256 a62b3ef9012cb9b7b03aee35575b20dde27e0ff75be65e6e6a0964f0a4b8da91, stored in the shared cache). No third-party code is used.

## Preflight

- tests/: 18 of 18 passed on 5 Dec (shares sum to 1, welfare equals total creator utility, bound matches the paper's column at 2 decimals, n = 2 K = 1 gives 4/3, runner refuses without a seal and refuses to overwrite).
- Baseline: 28 cells, 280 LPs, about 15 seconds of solver time in total (progress.jsonl).
- Power check: 10 seeds x 7 LP pairs at n = 4, 44 seconds wall time through prt heavy.
- Evaluation estimate: 28 cells x 2 models x 10 seeds = 560 LPs; n = 5 cells take about 1.5 seconds per 10 LPs under Gumbel, so a few minutes in total. Not yet run.
