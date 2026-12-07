import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import tvscore  # noqa: E402


def test_tv_matched_uses_keys_not_order():
    p = {"B": 1.0, "A": 0.0}
    q = {"A": 0.0, "B": 1.0}
    assert tvscore.tv_matched(p, q) == 0.0
    assert tvscore.tv_stored_order(p, q) == 1.0


def test_tv_matched_missing_key_is_zero():
    assert tvscore.tv_matched({"A": 1.0}, {"A": 0.5, "B": 0.5}) == pytest.approx(0.5)


def test_stored_order_length_mismatch():
    assert tvscore.tv_stored_order({"A": 1.0}, {"A": 0.5, "B": 0.5}) is None


def test_as_dict_parses_repr():
    assert tvscore.as_dict("{'A': 0.25}") == {"A": 0.25}


def test_multinomial_tv_point_mass_is_exact():
    rng = np.random.default_rng(0)
    assert tvscore.multinomial_tv({"A": 1.0, "B": 0.0}, {"A": 0.5, "B": 0.5}, 30, rng, 50) == pytest.approx(0.5)


def test_load_questions_skips_empty_human(tmp_path):
    f = tmp_path / "x.json"
    f.write_text('{"q1": {"avg_actual_results": {"A": 1.0}, "expected_results": {}},'
                 ' "q2": {"avg_actual_results": {"A": 1.0}, "expected_results": {"A": 1.0}}}')
    assert [q for q, _, _ in tvscore.load_questions(str(f))] == ["q2"]
