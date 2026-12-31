"""Validation tests for RICE and WSJF prioritization."""

import math
import pytest

from ai_product_manager.planning.prioritization import rank_features, rice_score, wsjf_score


def test_defaults_remain_usable():
    expected_impact = max(0.25, min(3.0, 5 / 3.33))
    assert rice_score({}) == pytest.approx((1 * expected_impact * 0.8) / 1)
    assert wsjf_score({}) == pytest.approx((5 + 1 + 1) / 1)
    assert rice_score({"reach": None, "effort_estimate": None}) == pytest.approx(
        (1 * expected_impact * 0.8) / 1
    )
    assert wsjf_score({"business_value": None, "job_size": None, "effort_estimate": None}) == pytest.approx(7)


def test_valid_boundary_values():
    assert rice_score({"reach": 0, "impact": 0.25, "confidence": 0, "effort_estimate": 0.5}) == 0
    assert rice_score({"reach": 2, "impact": 3, "confidence": 1, "effort_estimate": 2}) == pytest.approx(3)
    assert wsjf_score({"business_value": 0, "time_criticality": 0, "risk_reduction": 0, "job_size": 0.5}) == 0
    assert wsjf_score(
        {"business_value": 3, "time_criticality": 2, "risk_reduction": 1, "effort_estimate": 2}
    ) == pytest.approx(3)


@pytest.mark.parametrize(
    "feature",
    [
        {"reach": -0.1},
        {"reach": True},
        {"reach": float("nan")},
        {"reach": "many"},
        {"impact": 0.24},
        {"impact": 3.01},
        {"impact": float("inf")},
        {"confidence": -0.01},
        {"confidence": 1.01},
        {"confidence": False},
        {"effort_estimate": 0},
        {"effort_estimate": -1},
        {"effort_estimate": float("nan")},
        {"effort_estimate": True},
        {"value_score": -1},
        {"value_score": float("nan")},
    ],
)
def test_rice_rejects_invalid_inputs(feature):
    with pytest.raises(ValueError):
        rice_score(feature)


@pytest.mark.parametrize(
    "feature",
    [
        {"business_value": -1},
        {"business_value": float("nan")},
        {"business_value": True},
        {"time_criticality": -0.1},
        {"time_criticality": float("inf")},
        {"risk_reduction": -1},
        {"risk_reduction": "high"},
        {"job_size": 0},
        {"job_size": -2},
        {"job_size": float("nan")},
        {"job_size": True},
        {"effort_estimate": 0},
        {"value_score": -0.5},
    ],
)
def test_wsjf_rejects_invalid_inputs(feature):
    with pytest.raises(ValueError):
        wsjf_score(feature)


def test_rank_features_treats_invalid_scores_as_zero():
    features = [{"id": "bad"}, {"id": "good"}, {"id": "nan"}]

    def scorer(feature):
        if feature["id"] == "bad":
            raise ValueError("bad input")
        if feature["id"] == "nan":
            return math.nan
        return 2.0

    ranked = rank_features(features, scorer)
    assert [f["id"] for f in ranked] == ["good", "bad", "nan"]
    assert ranked[0]["_score"] == 2.0
    assert ranked[1]["_score"] == 0.0
    assert ranked[2]["_score"] == 0.0
