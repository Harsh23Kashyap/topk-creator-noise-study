"""Run the sealed scripts/run_eval.py once and keep a gzip receipt of the call.

Not sealed: it only wraps the sealed runner and does not change what it computes.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
from prt.integrity import run_with_receipt  # noqa: E402

INPUTS = ["PROTOCOL.md", "scripts/run_eval.py", "src/cce.py", "results/freeze.json"]


def main():
    receipt = os.path.join(ROOT, "results", "eval", "receipts", "run_eval.json.gz")
    rec = run_with_receipt([sys.executable, os.path.join(ROOT, "scripts", "run_eval.py")], receipt, cwd=ROOT,
                           timeout=3600, inputs=[os.path.join(ROOT, p) for p in INPUTS])
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"returncode {rec['returncode']} seconds {rec['seconds']} timed_out {rec['timed_out']}")
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
