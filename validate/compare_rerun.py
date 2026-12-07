"""Compare the clean rerun output with the sealed run by the PROTOCOL.md rerun tolerance.

Every PoA (560 values) must match to 1e-6 absolute; the primary mean d must match to 1e-6; the
verdict, seeds and cell keys must be identical. Writes results/rerun.json with exclusive create.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = "results/eval/poa_eval.json"
RERUN = "results/rerun-1/tree/results/eval/poa_eval.json"
TOL = 1e-6


def main():
    a = json.load(open(os.path.join(ROOT, ORIG)))
    b = json.load(open(os.path.join(ROOT, RERUN)))
    diffs, max_abs = [], 0.0
    for f in ("m", "seeds"):
        if a[f] != b[f]:
            diffs.append({"field": f, "sealed": a[f], "rerun": b[f]})
    ka = [(r["beta"], r["n"], r["K"]) for r in a["rows"]]
    kb = [(r["beta"], r["n"], r["K"]) for r in b["rows"]]
    if ka != kb:
        diffs.append({"field": "rows keys", "sealed": len(ka), "rerun": len(kb)})
    else:
        for ra, rb in zip(a["rows"], b["rows"]):
            for m in ("gumbel", "gaussian"):
                for s, v in ra[m].items():
                    d = abs(v - rb[m].get(s, float("inf")))
                    max_abs = max(max_abs, d)
                    if not d <= TOL:
                        diffs.append({"field": f"rows[beta={ra['beta']},n={ra['n']},K={ra['K']}].{m}.{s}",
                                      "sealed": v, "rerun": rb[m].get(s)})
            if abs(ra["bound"] - rb["bound"]) > TOL:
                diffs.append({"field": f"bound {ra['beta']},{ra['K']}", "sealed": ra["bound"], "rerun": rb["bound"]})
    pa, pb = a["primary"], b["primary"]
    for f in ("mean_d", "sd_d"):
        if abs(pa[f] - pb[f]) > TOL:
            diffs.append({"field": f"primary.{f}", "sealed": pa[f], "rerun": pb[f]})
    for x, y in zip(pa["ci95"] + pa["per_seed_d"], pb["ci95"] + pb["per_seed_d"]):
        if abs(x - y) > TOL:
            diffs.append({"field": "primary.ci95/per_seed_d", "sealed": x, "rerun": y})
    if pa["verdict"] != pb["verdict"]:
        diffs.append({"field": "primary.verdict", "sealed": pa["verdict"], "rerun": pb["verdict"]})
    record = {
        "label": "clean rerun",
        "environment": ("same locked .venv (uv.lock sha256 4e55d6dd...), no new environment build; sealed files copied "
                        "byte-identical into results/rerun-1/tree (hashes match results/freeze.json); python -B, "
                        "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, XDG_CACHE_HOME pointed at an empty directory"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONPATH=<toolkit> XDG_CACHE_HOME=<pkg>/results/rerun-1/nocache "
            "<pkg>/.venv/bin/python -B <pkg>/results/rerun-1/tree/scripts/run_eval.py",
            "python3 -B validate/compare_rerun.py"],
        "inputs": {"sealed": ORIG, "rerun": RERUN},
        "compared": ["m", "seeds", "rows[*].(beta,n,K)", "rows[*].gumbel.*", "rows[*].gaussian.*", "rows[*].bound",
                     "primary.per_seed_d", "primary.mean_d", "primary.sd_d", "primary.ci95", "primary.verdict"],
        "excluded_fields": ["progress.jsonl seconds (timings)"],
        "tolerances": {"PoA": TOL, "primary.mean_d": TOL, "verdict": "exact", "keys and seeds": "exact"},
        "values_compared": sum(len(r[m]) for r in a["rows"] for m in ("gumbel", "gaussian")),
        "max_abs_poa_difference": max_abs,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(ROOT, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({k: record[k] for k in ("matched", "values_compared", "max_abs_poa_difference")}))
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
