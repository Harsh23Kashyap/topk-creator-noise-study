"""Sealed evaluation: PoA under Gumbel and variance-matched Gaussian noise on evaluation seeds 100 to 109.

Primary endpoint: mean over seeds of d = PoA(Gaussian) - PoA(Gumbel), averaged over the six n = 4 cells
beta in {0.1, 0.5} x K in {2, 3, 4}. Secondary: every (beta, n, K) cell for n = 2 to 5 under both models.
"""
import json
import math
import os
import statistics
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
import cce  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

EVAL_SEEDS = range(100, 110)
M = 1000
BETAS = (0.1, 0.5)
PRIMARY_N, PRIMARY_KS = 4, (2, 3, 4)
MARGIN = 0.02
T_975_DF9 = 2.262


def preflight(root):
    seal = os.path.join(root, "results", "freeze.json")
    if not os.path.exists(seal):
        return ["no seal at results/freeze.json"]
    return check_seal(root)


def summarise(cells):
    per_seed = []
    for s in EVAL_SEEDS:
        diffs = [cells[(b, PRIMARY_N, k)]["gaussian"][str(s)] - cells[(b, PRIMARY_N, k)]["gumbel"][str(s)]
                 for b in BETAS for k in PRIMARY_KS]
        per_seed.append(sum(diffs) / len(diffs))
    mean, sd = statistics.mean(per_seed), statistics.stdev(per_seed)
    half = T_975_DF9 * sd / math.sqrt(len(per_seed))
    lo, hi = mean - half, mean + half
    if -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    elif lo > MARGIN:
        verdict = "gaussian higher PoA"
    elif hi < -MARGIN:
        verdict = "gaussian lower PoA"
    else:
        verdict = "inconclusive"
    return {"per_seed_d": per_seed, "mean_d": mean, "sd_d": sd, "ci95": [lo, hi], "margin": MARGIN,
            "verdict": verdict}


def run(root):
    out_dir = os.path.join(root, "results", "eval")
    progress = os.path.join(out_dir, "progress.jsonl")
    with open_new(os.path.join(out_dir, "poa_eval.json")) as f:
        cells = {}
        for b in BETAS:
            models = {"gumbel": cce.Gumbel(b), "gaussian": cce.Gaussian(b)}
            for n in range(2, 6):
                for k in range(1, n + 1):
                    t0 = time.time()
                    cell = {name: {str(s): cce.poa(cce.cluster_sizes(n, M, s), k, mdl)[0] for s in EVAL_SEEDS}
                            for name, mdl in models.items()}
                    cell["bound"] = cce.bound(b, k)
                    cells[(b, n, k)] = cell
                    append_progress(progress, {"beta": b, "n": n, "K": k, "seconds": round(time.time() - t0, 2)})
        rows = [{"beta": b, "n": n, "K": k, **v} for (b, n, k), v in cells.items()]
        json.dump({"m": M, "seeds": list(EVAL_SEEDS), "rows": rows, "primary": summarise(cells)}, f, indent=1)


def main():
    problems = preflight(ROOT)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    run(ROOT)


if __name__ == "__main__":
    main()
