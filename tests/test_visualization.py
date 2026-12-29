from decimal import Decimal

import pytest

from app.text_to_sql.schemas import SQLResult
from app.visualization.renderer import render_chart
from app.visualization.schemas import ChartSpec


@pytest.mark.parametrize(
    ("chart_type", "trace_type"),
    [
        ("bar", "bar"),
        ("line", "scatter"),
        ("scatter", "scatter"),
        ("pie", "pie"),
        ("histogram", "histogram"),
        ("box", "box"),
    ],
)
def test_render_chart(chart_type, trace_type):
    single_column = chart_type in ("histogram", "box")
    rows = [{"x": Decimal("1.5")}, {"x": Decimal("2.5")}]
    if not single_column:
        rows = [dict(row, y=i + 1) for i, row in enumerate(rows)]
    result = SQLResult(
        executed_sql="SELECT 1",
        columns=list(rows[0]),
        rows=rows,
        row_count=len(rows),
    )
    spec = ChartSpec(
        chart_type=chart_type,
        title="Example",
        x_column="x",
        y_column=None if single_column else "y",
    )

    figure = render_chart(spec, result)

    assert figure.data[0].type == trace_type
    assert figure.to_json()
    if single_column:
        assert list(figure.data[0].x) == [Decimal("1.5"), Decimal("2.5")]


@pytest.mark.parametrize("chart_type", ["histogram", "box"])
def test_distribution_chart_rejects_non_numeric_values(chart_type):
    result = SQLResult(
        executed_sql="SELECT 1",
        columns=["label"],
        rows=[{"label": "not numeric"}],
        row_count=1,
    )
    spec = ChartSpec(chart_type=chart_type, title="Invalid", x_column="label")

    with pytest.raises(ValueError, match="must contain numeric values"):
        render_chart(spec, result)


def test_heatmap_preserves_matrix_and_missing_coordinates():
    result = SQLResult(
        executed_sql="SELECT 1",
        columns=["state", "status", "count"],
        rows=[
            {"state": "SP", "status": "delivered", "count": 100},
            {"state": "RJ", "status": "delivered", "count": 50},
            {"state": "SP", "status": "canceled", "count": 2},
        ],
        row_count=3,
    )
    spec = ChartSpec(
        chart_type="heatmap",
        title="Orders by state and status",
        x_column="state",
        y_column="status",
        z_column="count",
    )

    figure = render_chart(spec, result)
    trace = figure.data[0]

    assert trace.type == "heatmap"
    assert list(trace.x) == ["SP", "RJ"]
    assert list(trace.y) == ["delivered", "canceled"]
    assert [list(row) for row in trace.z] == [[100, 50], [2, None]]
    assert figure.to_json()


@pytest.mark.parametrize(
    ("rows", "z_column", "error"),
    [
        ([{"x": "A", "y": "B", "z": 1}], None, "Invalid Z column"),
        ([{"x": "A", "y": "B", "z": "text"}], "z", "numeric values"),
        ([{"x": None, "y": "B", "z": 1}], "z", "coordinates cannot be null"),
        ([{"x": "A", "y": "B", "z": 1}] * 2, "z", "Duplicate heatmap coordinates"),
    ],
)
def test_invalid_heatmap(rows, z_column, error):
    result = SQLResult(
        executed_sql="SELECT 1",
        columns=["x", "y", "z"],
        rows=rows,
        row_count=len(rows),
    )
    spec = ChartSpec(
        chart_type="heatmap",
        title="Invalid",
        x_column="x",
        y_column="y",
        z_column=z_column,
    )

    with pytest.raises(ValueError, match=error):
        render_chart(spec, result)
