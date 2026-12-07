"""Baseline: worst-case PoA over development seeds 0 to 9 on Dataset-1, Gumbel model (paper's setting)."""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
import cce  # noqa: E402
from prt.integrity import append_progress, open_new  # noqa: E402

DEV_SEEDS = range(10)
M = 1000


def main():
    out = os.path.join(ROOT, "results", "baseline", "poa_dev.json")
    progress = os.path.join(ROOT, "results", "baseline", "progress.jsonl")
    with open_new(out) as f:
        rows = []
        for beta in (0.1, 0.5):
            model = cce.Gumbel(beta)
            for n in range(2, 6):
                for K in range(1, n + 1):
                    t0 = time.time()
                    vals = [cce.poa(cce.cluster_sizes(n, M, s), K, model)[0] for s in DEV_SEEDS]
                    row = {"beta": beta, "n": n, "K": K, "worst": max(vals), "mean": sum(vals) / len(vals),
                           "per_seed": vals, "bound": cce.bound(beta, K), "seconds": round(time.time() - t0, 2)}
                    rows.append(row)
                    append_progress(progress, {k: row[k] for k in ("beta", "n", "K", "worst", "seconds")})
        json.dump({"m": M, "seeds": list(DEV_SEEDS), "model": "gumbel", "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main()
