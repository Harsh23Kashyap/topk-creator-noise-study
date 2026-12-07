import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import run_eval  # noqa: E402


def test_preflight_refuses_without_seal(tmp_path):
    assert run_eval.preflight(str(tmp_path)) == ["no seal at results/freeze.json"]


def test_preflight_reports_changed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    assert run_eval.preflight(str(tmp_path)) == ["changed: a.txt"]


def test_run_refuses_to_overwrite(tmp_path):
    out = tmp_path / "results" / "eval"
    out.mkdir(parents=True)
    (out / "poa_eval.json").write_text("{}")
    with pytest.raises(FileExistsError):
        run_eval.run(str(tmp_path))


def _cells(delta):
    cells = {}
    for b in run_eval.BETAS:
        for k in run_eval.PRIMARY_KS:
            cells[(b, run_eval.PRIMARY_N, k)] = {
                "gumbel": {str(s): 1.2 for s in run_eval.EVAL_SEEDS},
                "gaussian": {str(s): 1.2 + delta + 0.001 * (s % 2) for s in run_eval.EVAL_SEEDS}}
    return cells


@pytest.mark.parametrize("delta,verdict", [(0.0, "tie"), (0.05, "gaussian higher PoA"),
                                           (-0.05, "gaussian lower PoA"), (0.0195, "inconclusive")])
def test_summarise_verdicts(delta, verdict):
    assert run_eval.summarise(_cells(delta))["verdict"] == verdict
