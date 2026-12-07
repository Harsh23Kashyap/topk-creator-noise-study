"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    ev = json.load(open(os.path.join(PKG, "results", "eval", "poa_eval.json")))
    seeds = [str(x) for x in ev["seeds"]]
    if data["seeds"] != ev["seeds"]:
        problems.append("seeds differ")
    for k in ("mean_d", "sd_d", "ci95", "margin", "verdict"):
        if data["primary"][k] != ev["primary"][k]:
            problems.append(f"primary {k} differs")
    if len(data["cells"]) != len(ev["rows"]):
        problems.append("cell count differs")
    for cell, row in zip(data["cells"], ev["rows"]):
        for k in ("beta", "n", "K", "bound"):
            if cell[k] != row[k]:
                problems.append(f"cell {row['beta']},{row['n']},{row['K']}: {k} differs")
        for model in ("gumbel", "gaussian"):
            if cell[model] != [row[model][s] for s in seeds]:
                problems.append(f"cell {row['beta']},{row['n']},{row['K']}: {model} values differ")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
