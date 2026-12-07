# scripts

- baseline.py: Gumbel PoA on development seeds 0 to 9 (results/baseline/).
- power_check.py: the primary difference on development seeds (results/power/).
- run_eval.py: the sealed evaluation on seeds 100 to 109 (results/eval/poa_eval.json). Refuses to overwrite.
- run_eval_with_receipt.py: unsealed wrapper that runs run_eval.py and writes a gzip receipt.
