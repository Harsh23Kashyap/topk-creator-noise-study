"""Independent validator for results/eval/poa_eval.json.

Uses only the raw output file, PROTOCOL.md and the paper's definitions (Theorem 1 bound,
PoA = max welfare / min CCE welfare, so PoA >= 1). Imports nothing from src/ or scripts/.

Usage: python3 validate/validate_eval.py [--write results/extension-validation.json]
"""
import copy
import hashlib
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "results/eval/poa_eval.json"
SEEDS = [str(s) for s in range(100, 110)]
BETAS = (0.1, 0.5)
PRIMARY_N, PRIMARY_KS = 4, (2, 3, 4)
MARGIN = 0.02
T975_DF9 = 2.262
TOL = 1e-12
# sha256 of results/eval/poa_eval.json, taken on 5 Dec before any validation edit (file written 15:31 by stage 9)
PINNED_SHA256 = "d1453bb91994bc38cb5665a5a00842d5d0495134b685ef6979e0c33c891a7e39"
# values stated in CONTINUATION.md for stage 9, checked against the raw file
STAGE9_CLAIMS = {"mean_d": 0.00315, "sd_d": 0.00123, "ci_lo": 0.00227, "ci_hi": 0.00403,
                 "bound_hits": 0, "k1_max_abs_d": 1e-9}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def bound(beta, k):
    """Theorem 1: PoA < 1 + 1/c(beta, K), c = (b+1) log(b+K) / ((b+K)(log(b+K) - log K)), b = e^(1/beta) - 1."""
    b = math.expm1(1.0 / beta)
    c = (b + 1) * math.log(b + k) / ((b + k) * (math.log(b + k) - math.log(k)))
    return 1 + 1 / c


def expected_grid():
    return [(b, n, k) for b in BETAS for n in range(2, 6) for k in range(1, n + 1)]


def recompute_primary(cells):
    per_seed = []
    for s in SEEDS:
        diffs = [cells[(b, PRIMARY_N, k)]["gaussian"][s] - cells[(b, PRIMARY_N, k)]["gumbel"][s]
                 for b in BETAS for k in PRIMARY_KS]
        per_seed.append(sum(diffs) / len(diffs))
    mean, sd = statistics.mean(per_seed), statistics.stdev(per_seed)
    half = T975_DF9 * sd / math.sqrt(len(per_seed))
    lo, hi = mean - half, mean + half
    if -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    elif lo > MARGIN:
        verdict = "gaussian higher PoA"
    elif hi < -MARGIN:
        verdict = "gaussian lower PoA"
    else:
        verdict = "inconclusive"
    return {"per_seed_d": per_seed, "mean_d": mean, "sd_d": sd, "ci95": [lo, hi], "verdict": verdict}


def secondaries(cells):
    worst = {key: {m: max(c[m][s] for s in SEEDS) for m in ("gumbel", "gaussian")} for key, c in cells.items()}
    bound_hits = sum(1 for (b, n, k) in cells if worst[(b, n, k)]["gaussian"] >= bound(b, k))
    k_steps = k_rises = 0
    for b in BETAS:
        for n in range(2, 6):
            for k in range(2, n + 1):
                k_steps += 1
                if worst[(b, n, k)]["gaussian"] > worst[(b, n, k - 1)]["gaussian"] + 0.02:
                    k_rises += 1
    beta_cells = beta_lower = k1_rows = k1_equal = 0
    for n in range(2, 6):
        for k in range(1, n + 1):
            lo, hi = worst[(0.5, n, k)]["gaussian"], worst[(0.1, n, k)]["gaussian"]
            if k == 1:
                k1_rows += 1
                k1_equal += round(lo, 3) == round(hi, 3)
            else:
                beta_cells += 1
                beta_lower += lo < hi
    per_cell_d = {f"beta={b},n={n},K={k}": statistics.mean(cells[(b, n, k)]["gaussian"][s] - cells[(b, n, k)]["gumbel"][s]
                                                           for s in SEEDS)
                  for (b, n, k) in cells if n in (2, 3, 5)}
    k1 = max(abs(cells[(b, n, 1)]["gaussian"][s] - cells[(b, n, 1)]["gumbel"][s])
             for b in BETAS for n in range(2, 6) for s in SEEDS)
    return {"bound_hits": bound_hits, "bound_cells": len(cells),
            "k_order_rises": k_rises, "k_order_steps": k_steps,
            "beta_order_lower": beta_lower, "beta_order_cells": beta_cells,
            "k1_equal_across_beta": k1_equal, "k1_rows": k1_rows,
            "k1_max_abs_d": k1, "per_cell_mean_d_n235": per_cell_d}


def validate(data):
    """Return (checks, recomputed). Every check must hold for the file to pass."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    digest = hashlib.sha256(json.dumps(data, indent=1).encode()).hexdigest()
    add("content hash equals the pinned sha256 of the raw file", digest == PINNED_SHA256, digest)
    add("top-level keys", set(data) == {"m", "seeds", "rows", "primary"}, str(sorted(data)))
    add("m = 1000", data.get("m") == 1000, str(data.get("m")))
    add("seeds are 100 to 109 in order", [str(s) for s in data.get("seeds", [])] == SEEDS, str(data.get("seeds")))
    rows = data.get("rows", [])
    keys = [(r.get("beta"), r.get("n"), r.get("K")) for r in rows]
    add("28 cells in protocol order (beta, n = 2 to 5, K = 1 to n)", keys == expected_grid(),
        f"{len(keys)} rows")
    member_ok = all(isinstance(r.get(m), dict) and list(r[m]) == SEEDS for r in rows for m in ("gumbel", "gaussian"))
    add("each cell has both models and exactly seeds 100 to 109", member_ok)
    if not (keys == expected_grid() and member_ok):
        return checks, {}
    cells = {(r["beta"], r["n"], r["K"]): r for r in rows}
    vals = [r[m][s] for r in rows for m in ("gumbel", "gaussian") for s in SEEDS]
    add("560 finite PoA values", len(vals) == 560 and all(isinstance(v, float) and math.isfinite(v) for v in vals),
        f"{len(vals)} values")
    add("PoA >= 1 everywhere (max W / min CCE W)", min(vals) >= 1 - 1e-9, f"min {min(vals)}")
    bad_bound = [k for k, c in cells.items() if abs(c["bound"] - bound(k[0], k[2])) > 1e-12]
    add("stored bound equals 1 + 1/c(beta, K) recomputed", not bad_bound, str(bad_bound))
    over = [(k, s) for k, c in cells.items() for s in SEEDS if c["gumbel"][s] > bound(k[0], k[2]) + 1e-9]
    add("Gumbel PoA within the Theorem 1 bound in every cell and seed", not over, f"{len(over)} of 280 over")
    n2 = [k for k, c in cells.items() if k[1] == 2 and any(len({c[m][s] for s in SEEDS}) != 1 for m in ("gumbel", "gaussian"))]
    add("n = 2 cells identical across seeds (sizes 500, 500 every seed)", not n2, str(n2))
    k1_beta = [(n, s) for n in range(2, 6) for s in SEEDS
               if abs(cells[(0.1, n, 1)]["gumbel"][s] - cells[(0.5, n, 1)]["gumbel"][s]) > 1e-9]
    add("K = 1 Gumbel PoA does not depend on beta", not k1_beta, f"{len(k1_beta)} of 40 differ")

    rec = recompute_primary(cells)
    stored = data["primary"]
    same_seed = len(stored.get("per_seed_d", [])) == 10 and all(
        abs(a - b) <= TOL for a, b in zip(stored["per_seed_d"], rec["per_seed_d"]))
    add("per-seed d_s matches stored primary", same_seed)
    for f in ("mean_d", "sd_d"):
        add(f"{f} matches", abs(stored.get(f, float("nan")) - rec[f]) <= TOL, f"stored {stored.get(f)} recomputed {rec[f]}")
    add("ci95 matches", all(abs(a - b) <= TOL for a, b in zip(stored.get("ci95", [9, 9]), rec["ci95"])),
        f"recomputed {rec['ci95']}")
    add("verdict matches", stored.get("verdict") == rec["verdict"], f"stored {stored.get('verdict')} recomputed {rec['verdict']}")
    add("margin is 0.02", stored.get("margin") == MARGIN)

    sec = secondaries(cells)
    c = STAGE9_CLAIMS
    add("stage 9 reported mean, sd, interval to stated rounding",
        abs(rec["mean_d"] - c["mean_d"]) < 5e-6 and abs(rec["sd_d"] - c["sd_d"]) < 5e-6
        and abs(rec["ci95"][0] - c["ci_lo"]) < 5e-6 and abs(rec["ci95"][1] - c["ci_hi"]) < 5e-6)
    add("stage 9 bound count 0 of 28", sec["bound_hits"] == c["bound_hits"], f"{sec['bound_hits']} of {sec['bound_cells']}")
    add("mechanism check: K = 1 |d| below 1e-9", sec["k1_max_abs_d"] < c["k1_max_abs_d"], f"{sec['k1_max_abs_d']:.3g}")
    return checks, {"primary_endpoint": rec["mean_d"], "primary": rec, "secondary": sec}


def corruptions(data):
    out = []
    d = copy.deepcopy(data)
    d["rows"][6], d["rows"][7] = d["rows"][7], d["rows"][6]
    out.append(("reorder: swap two rows", d))
    d = copy.deepcopy(data)
    r = next(r for r in d["rows"] if (r["beta"], r["n"], r["K"]) == (0.1, 4, 3))
    r["gaussian"]["100"], r["gaussian"]["101"] = r["gaussian"]["101"], r["gaussian"]["100"]
    out.append(("reorder: swap two seeds' Gaussian values in a primary cell", d))
    d = copy.deepcopy(data)
    r = next(r for r in d["rows"] if (r["beta"], r["n"], r["K"]) == (0.5, 4, 2))
    r["gaussian"]["103"] += 0.001
    out.append(("score change: +0.001 on one Gaussian PoA", d))
    d = copy.deepcopy(data)
    r = next(r for r in d["rows"] if (r["beta"], r["n"], r["K"]) == (0.1, 5, 4))
    r["gaussian"]["104"] += 0.001
    out.append(("score change: +0.001 on a non-primary cell", d))
    d = copy.deepcopy(data)
    del d["rows"][3]["gumbel"]["109"]
    out.append(("membership change: drop one seed from a cell", d))
    d = copy.deepcopy(data)
    d["rows"].pop()
    out.append(("membership change: drop one cell", d))
    d = copy.deepcopy(data)
    r = next(r for r in d["rows"] if (r["beta"], r["n"], r["K"]) == (0.1, 4, 4))
    r["gumbel"], r["gaussian"] = r["gaussian"], r["gumbel"]
    out.append(("label flip: swap gumbel and gaussian in a primary cell", d))
    d = copy.deepcopy(data)
    d["primary"]["verdict"] = "inconclusive"
    out.append(("label flip: verdict changed", d))
    return out


def main():
    raw = os.path.join(ROOT, RAW)
    with open(raw) as f:
        data = json.load(f)
    checks, recomputed = validate(data)
    with open(os.path.join(ROOT, "results", "freeze.json")) as f:
        seal = json.load(f)
    seal_ok = all(sha256(os.path.join(ROOT, p)) == h for p, h in seal["files"].items())
    checks.append({"name": "sealed files match results/freeze.json hashes", "ok": seal_ok,
                   "detail": f"{len(seal['files'])} files"})
    tests = []
    for name, bad in corruptions(data):
        bad_checks, _ = validate(bad)
        failed = [c["name"] for c in bad_checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {"validator": "validate/validate_eval.py", "inputs": {RAW: sha256(raw),
              "PROTOCOL.md": sha256(os.path.join(ROOT, "PROTOCOL.md"))},
              "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    text = json.dumps(record, indent=1)
    if "--write" in sys.argv:
        out = os.path.join(ROOT, sys.argv[sys.argv.index("--write") + 1])
        with open(out, "x") as f:
            f.write(text + "\n")
    print(text)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
