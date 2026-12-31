"""Prioritization frameworks: RICE and WSJF.

All functions accept a feature dict with optional fields.
If fields are missing, sensible defaults are used so the functions remain usable.

Expected optional fields:
- RICE: reach (users per time), impact (0.25..3.0), confidence (0..1), effort_estimate (story points)
- WSJF: business_value, time_criticality, risk_reduction, job_size (or effort_estimate)
"""
import math
from typing import Dict, List


def _number(f: Dict, key: str, default: float, *, minimum=None, maximum=None, exclusive_minimum=False) -> float:
    raw = f.get(key)
    if raw is None:
        raw = default
    if isinstance(raw, bool):
        raise ValueError(f"{key} must be a finite number")
    try:
        value = float(raw)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{key} must be a finite number") from exc
    if not math.isfinite(value):
        raise ValueError(f"{key} must be a finite number")
    if minimum is not None and (value <= minimum if exclusive_minimum else value < minimum):
        raise ValueError(f"{key} is out of range")
    if maximum is not None and value > maximum:
        raise ValueError(f"{key} is out of range")
    return value


def _value_score(f: Dict) -> float:
    raw = f.get("value_score")
    if raw is None or raw == "":
        raw = 5
    return _number({"value_score": raw}, "value_score", 5, minimum=0)


def rice_score(f: Dict) -> float:
    reach = _number(f, "reach", 1, minimum=0)
    value_score = _value_score(f)
    if f.get("impact") is None:
        impact = max(0.25, min(3.0, value_score / 3.33))  # map value_score 1-10 -> ~0.3-3
    else:
        impact = _number(f, "impact", 1, minimum=0.25, maximum=3.0)
    confidence = _number(f, "confidence", 0.8, minimum=0, maximum=1)
    effort = _number(f, "effort_estimate", 1, minimum=0, exclusive_minimum=True)
    return (reach * impact * confidence) / effort


def wsjf_score(f: Dict) -> float:
    business_value = _number(f, "business_value", _value_score(f), minimum=0)
    time_criticality = _number(f, "time_criticality", 1, minimum=0)
    risk_reduction = _number(f, "risk_reduction", 1, minimum=0)
    raw_job_size = f.get("job_size")
    if raw_job_size is None:
        raw_job_size = f.get("effort_estimate")
        if raw_job_size is None:
            raw_job_size = 1
    job_size = _number({"job_size": raw_job_size}, "job_size", 1, minimum=0, exclusive_minimum=True)
    return (business_value + time_criticality + risk_reduction) / job_size


def rank_features(features: List[Dict], scorer) -> List[Dict]:
    scored = []
    for f in features:
        try:
            score = float(scorer(f))
            if not math.isfinite(score):
                score = 0.0
        except Exception:
            score = 0.0
        scored.append({**f, "_score": score})
    return sorted(scored, key=lambda x: x["_score"], reverse=True)
