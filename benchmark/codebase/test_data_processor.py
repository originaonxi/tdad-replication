import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from data_processor import normalize, moving_average, outlier_score, percentile_rank

def test_normalize_basic():
    result = normalize([0, 5, 10])
    assert result == [0.0, 0.5, 1.0]

def test_normalize_empty(): assert normalize([]) == []

def test_normalize_same():
    result = normalize([5, 5, 5])
    assert result == [0.5, 0.5, 0.5]

def test_moving_average_basic():
    result = moving_average([1, 2, 3, 4, 5], 3)
    assert result == [2.0, 3.0, 4.0]

def test_moving_average_too_large():
    with pytest.raises(ValueError): moving_average([1, 2], 5)

def test_outlier_score_basic():
    scores = outlier_score([1, 2, 3, 4, 100])
    assert scores[-1] > scores[0]

def test_outlier_score_empty():
    assert outlier_score([5]) == [0.0]

def test_percentile_rank_basic():
    result = percentile_rank(3, [1, 2, 3, 4, 5])
    assert result == 40.0

def test_percentile_rank_empty():
    assert percentile_rank(5, []) == 0.0
