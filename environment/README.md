# Environment: topk-creator-noise-study

Python 3.12 with three pinned packages (numpy 2.2.6, scipy 1.15.3, pytest 8.4.1), locked in ../uv.lock.

Fresh machine (macOS or Linux, uv 0.11 or later):

    cd topk-creator-noise-study
    uv sync --frozen
    .venv/bin/python -m pytest -q tests

The runners also import prt.integrity from the prt toolkit, found at ../../toolkit relative to the package. No network, GPU or credentials are needed at run time.

Run order: scripts/baseline.py (development seeds 0 to 9), scripts/power_check.py (development seeds), then scripts/run_eval.py (evaluation seeds 100 to 109, only after the seal in results/freeze.json). Each refuses to overwrite its output file.
