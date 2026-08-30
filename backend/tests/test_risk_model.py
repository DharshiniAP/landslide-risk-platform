"""
Unit tests for the risk-scoring engine. No network calls -- pure logic tests.
Run: pytest backend/tests/test_risk_model.py -v
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.services.risk_model import risk_score, backtest


def test_normal_input_produces_score():
    result = risk_score(
        rainfall_3day=80, rainfall_7day=150, soil_moisture=0.6,
        slope_deg=35, dist_to_nearest_event_km=0.5,
    )
    assert result["score"] is not None
    assert 0 <= result["score"] <= 100
    assert result["severity_bucket"] in ("low", "medium", "high", "critical")


def test_missing_soil_moisture_degrades_gracefully():
    result = risk_score(
        rainfall_3day=50, rainfall_7day=100, soil_moisture=None,
        slope_deg=20, dist_to_nearest_event_km=2,
    )
    assert "soil_moisture" in result["missing_fields"]
    # Should not crash, should still return a (partial) score, not fabricate
    assert result["score"] is not None or result["severity_bucket"] == "insufficient_data"


def test_extreme_rainfall_does_not_break_score():
    result = risk_score(
        rainfall_3day=9999, rainfall_7day=9999, soil_moisture=0.5,
        slope_deg=25, dist_to_nearest_event_km=1,
    )
    # Should be capped by normalization, not overflow past 100
    assert result["score"] <= 100


def test_zone_with_no_nearby_events():
    result = risk_score(
        rainfall_3day=100, rainfall_7day=150, soil_moisture=0.5,
        slope_deg=30, dist_to_nearest_event_km=50,  # very far
    )
    assert result["factor_breakdown"]["proximity_contribution"] < 1  # near-zero contribution


def test_high_severity_scores_higher_than_low():
    high = risk_score(rainfall_3day=180, rainfall_7day=300, soil_moisture=0.9, slope_deg=45, dist_to_nearest_event_km=0.1)
    low = risk_score(rainfall_3day=5, rainfall_7day=10, soil_moisture=0.1, slope_deg=5, dist_to_nearest_event_km=20)
    assert high["score"] > low["score"]


def test_backtest_honest_reporting():
    events = [{"lat": 23.73, "lng": 92.72}, {"lat": 23.74, "lng": 92.71}]
    zones = [
        {"lat": 23.73, "lng": 92.72, "score": 75},   # matches event 1, high
        {"lat": 23.74, "lng": 92.71, "score": 40},   # matches event 2, not high
    ]
    result = backtest(events, zones, high_risk_threshold=60)
    assert result["hit_count"] == 1
    assert result["total"] == 2
    assert "not a formal precision/recall" in result["note"]


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
