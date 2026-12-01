import json
import os
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import run_evaluation  # noqa: E402


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="seal"):
        run_evaluation.main(str(tmp_path))


def test_refuses_changed_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        run_evaluation.main(str(tmp_path))


def test_refuses_overwrite(tmp_path):
    (tmp_path / "results" / "eval").mkdir(parents=True)
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    (tmp_path / "results" / "eval" / "evaluation.json").write_text("{}")
    with pytest.raises(SystemExit, match="overwrite"):
        run_evaluation.main(str(tmp_path))


def test_classify_outcomes():
    c = run_evaluation.classify
    assert c(0.03, 0.01, 0.05).startswith("supports")
    assert c(-0.03, -0.05, -0.01).startswith("refutes")
    assert c(0.0, -0.02, 0.02).startswith("tie")
    assert c(0.0, -0.06, 0.06).startswith("inconclusive")
