import pytest

from app.analytics.calculations import (
    calculate_correlation,
    calculate_growth,
    calculate_percentage,
    detect_anomalies,
    summarize_column,
)
from app.text_to_sql.schemas import SQLResult


def make_result(rows):
    return SQLResult(
        executed_sql="SELECT test_data",
        columns=list(rows[0]),
        rows=rows,
        row_count=len(rows),
    )


def test_summary():
    result = make_result(
        [
            {"value": 10},
            {"value": 20},
            {"value": 30},
        ]
    )

    summary = summarize_column(result, "value")

    assert summary["sum"] == 60
    assert summary["mean"] == 20
    assert summary["median"] == 20


def test_percentage():
    assert calculate_percentage(25, 100) == 25


def test_growth():
    assert calculate_growth(100, 125) == 25
    assert calculate_growth(100, 80) == -20


def test_division_by_zero():
    with pytest.raises(ValueError):
        calculate_percentage(10, 0)


def test_invalid_numeric_data():
    result = make_result([{"value": "invalid"}])

    with pytest.raises(TypeError):
        summarize_column(result, "value")


def test_correlation():
    result = make_result(
        [
            {"x": 1, "y": 2},
            {"x": 2, "y": 4},
            {"x": 3, "y": 6},
        ]
    )

    assert calculate_correlation(result, "x", "y") == pytest.approx(1.0)


def test_anomaly_detection():
    result = make_result([{"value": 10}] * 12 + [{"value": 1000}])

    anomalies = detect_anomalies(result, "value")

    assert len(anomalies) == 1
    assert anomalies[0]["row"]["value"] == 1000
