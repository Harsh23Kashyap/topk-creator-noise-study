"""Check an exported cell against the published data.json: hash, claim ids and every value. Exit 1 on any mismatch."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def published():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to the site")


def main(path):
    exp = json.load(open(path))
    data = published()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("published data.json does not match its own hash")
    if exp.get("schema") != 1 or exp.get("data_sha256") != data["data_sha256"] or exp.get("package_version") != data["package_version"]:
        problems.append("export provenance does not match the published data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("export claim ids are missing or unknown")
    cell = exp.get("cell", {})
    match = [c for c in data["cells"] if (c["beta"], c["n"], c["K"]) == (cell.get("beta"), cell.get("n"), cell.get("K"))]
    if len(match) != 1:
        problems.append("exported cell is not in the published data")
    else:
        src = match[0]
        if cell.get("seeds") != data["seeds"] or cell.get("bound") != src["bound"]:
            problems.append("seeds or bound differ")
        if cell.get("gumbel") != src["gumbel"] or cell.get("gaussian") != src["gaussian"]:
            problems.append("PoA values differ")
        d = [g - u for g, u in zip(src["gaussian"], src["gumbel"])]
        if len(cell.get("difference", [])) != len(d) or any(abs(a - b) > 1e-12 for a, b in zip(cell["difference"], d)):
            problems.append("differences do not recompute")
        elif abs(cell.get("mean_difference", float("nan")) - sum(d) / len(d)) > 1e-12:
            problems.append("mean difference does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"beta {cell.get('beta')}, n {cell.get('n')}, K {cell.get('K')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
