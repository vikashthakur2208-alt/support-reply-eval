import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from run_eval import load_cases, score_reply


CASE = {
    "must_include": ["order number"],
    "must_avoid": ["guaranteed delivery"],
}


def test_full_coverage_no_violation_scores_5():
    assert score_reply(CASE, "Please send your order number.")["score_1_to_5"] == 5


def test_violation_lowers_score():
    reply = "Guaranteed delivery tomorrow! Send your order number."
    assert score_reply(CASE, reply)["score_1_to_5"] < 5


def test_score_stays_in_range():
    case = {"must_include": ["a", "b"], "must_avoid": ["x", "y", "z"]}
    score = score_reply(case, "x y z")["score_1_to_5"]
    assert 1 <= score <= 5


def test_all_cases_have_required_fields():
    for case in load_cases():
        assert case["id"] and case["prompt"]
        assert "must_include" in case and "must_avoid" in case
