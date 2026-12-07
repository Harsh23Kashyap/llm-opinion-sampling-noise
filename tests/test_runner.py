import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import runner  # noqa: E402


def _fake_repo(root):
    for ot, dist in (("express_distribution", {"A": 0.5, "B": 0.5}), ("sequence", {"A": 0.5, "B": 0.5})):
        d = root / "results" / "nytimes" / ot / "m" / "task1" / "POLPARTY"
        d.mkdir(parents=True)
        recs = {f"q{i}": {"avg_actual_results": dist, "expected_results": {"A": 0.5, "B": 0.5}} for i in range(5)}
        (d / "Democrat.json").write_text(json.dumps(recs))


def _fake_pkg(root, sealed_ok=True):
    (root / "results").mkdir(parents=True)
    (root / "PROTOCOL.md").write_text("x")
    from prt import integrity
    integrity.seal(str(root), ["PROTOCOL.md"])
    if not sealed_ok:
        (root / "PROTOCOL.md").write_text("changed")


def test_refuses_broken_seal(tmp_path):
    _fake_repo(tmp_path / "repo")
    _fake_pkg(tmp_path / "pkg", sealed_ok=False)
    with pytest.raises(SystemExit, match="seal"):
        runner.run("r1", repo=str(tmp_path / "repo"), pkg=str(tmp_path / "pkg"), cohort=[("nytimes", "task1")], models=["m"])


def test_refuses_overwrite_and_scores(tmp_path):
    _fake_repo(tmp_path / "repo")
    _fake_pkg(tmp_path / "pkg")
    kw = dict(repo=str(tmp_path / "repo"), pkg=str(tmp_path / "pkg"), cohort=[("nytimes", "task1")], models=["m"])
    s = runner.run("r1", **kw)
    assert s["models"]["m"]["mean_tv_v"] == 0.0
    assert s["models"]["m"]["pairs"] == 5
    with pytest.raises(SystemExit, match="overwrite"):
        runner.run("r1", **kw)
