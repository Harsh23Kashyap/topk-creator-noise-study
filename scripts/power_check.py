"""Discriminating-power check on development seeds 0 to 9: per-instance paired difference
d = PoA(Gaussian) - PoA(Gumbel) at n = 4, averaged over beta in {0.1, 0.5} and K in {2, 3, 4}."""
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
import cce  # noqa: E402
from prt.integrity import open_new  # noqa: E402

N, M, CELLS, SEEDS = 4, 1000, [(b, k) for b in (0.1, 0.5) for k in (2, 3, 4)], range(10)


def main():
    models = {b: (cce.Gumbel(b), cce.Gaussian(b)) for b in (0.1, 0.5)}
    per_seed = []
    for s in SEEDS:
        sizes = cce.cluster_sizes(N, M, s)
        diffs = []
        for b, k in CELLS:
            gum, gau = models[b]
            diffs.append(cce.poa(sizes, k, gau)[0] - cce.poa(sizes, k, gum)[0])
        k1 = cce.poa(sizes, 1, models[0.1][1])[0] - cce.poa(sizes, 1, models[0.1][0])[0]
        per_seed.append({"seed": s, "d_cells": diffs, "d": sum(diffs) / len(diffs), "k1_check": k1})
    ds = [r["d"] for r in per_seed]
    sd = statistics.stdev(ds)
    n_needed = math.ceil((1.96 * sd / 0.01) ** 2)
    with open_new(os.path.join(ROOT, "results", "power", "power_dev.json")) as f:
        json.dump({"per_seed": per_seed, "mean_d": statistics.mean(ds), "sd_d": sd,
                   "n_for_halfwidth_0.01": n_needed}, f, indent=1)


if __name__ == "__main__":
    main()
