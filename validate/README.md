# validate

- validate_eval.py: standard library only. Checks results/eval/poa_eval.json against its pinned hash and PROTOCOL.md, recomputes the primary and secondary results, and runs 8 corruption tests. Prints JSON; --write <path> saves it and refuses to overwrite.
- compare_rerun.py: compares the clean rerun output with the sealed run and writes results/rerun.json once.
