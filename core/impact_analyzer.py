"""
Validates TDAD's impact prediction accuracy.
Measures: did the graph correctly predict which tests broke?
"""

from __future__ import annotations
from typing import List, Dict

def evaluate_impact_prediction(
    predicted_top_tests: List[str],
    actual_regressions: List[str],
    all_tests: List[str],
) -> Dict[str, float]:
    """
    Evaluate how well the graph predicted which tests would be affected.

    Metrics:
    - precision: of predicted tests, what fraction actually had issues?
    - recall: of actual regressions, what fraction did we predict?
    - top_k_hit_rate: did any of our top-K predictions match actual regressions?
    """
    if not actual_regressions:
        return {
            "precision": 1.0,
            "recall": 1.0,
            "top_k_hit_rate": 1.0,
            "note": "no_regressions"
        }

    predicted_set = set(predicted_top_tests)
    actual_set = set(actual_regressions)

    hits = predicted_set & actual_set

    precision = len(hits) / max(len(predicted_set), 1)
    recall = len(hits) / max(len(actual_set), 1)
    top_k_hit = 1.0 if hits else 0.0

    return {
        "precision": precision,
        "recall": recall,
        "top_k_hit_rate": top_k_hit,
        "predicted": list(predicted_set),
        "actual_regressions": list(actual_set),
        "hits": list(hits),
    }
