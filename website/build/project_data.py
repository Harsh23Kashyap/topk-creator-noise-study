"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EVAL = "results/eval/poa_eval.json"
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    ev = json.load(open(os.path.join(PKG, EVAL)))
    seeds = [str(x) for x in ev["seeds"]]
    data["seeds"] = ev["seeds"]
    data["eval_sha256"] = sha256(os.path.join(PKG, EVAL))
    data["primary"] = {k: ev["primary"][k] for k in ("mean_d", "sd_d", "ci95", "margin", "verdict")}
    data["cells"] = [{"beta": r["beta"], "n": r["n"], "K": r["K"], "bound": r["bound"],
                      "gumbel": [r["gumbel"][s] for s in seeds], "gaussian": [r["gaussian"][s] for s in seeds]} for r in ev["rows"]]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
