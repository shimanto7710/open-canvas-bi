from decimal import Decimal
from math import isfinite

from app.text_to_sql.schemas import SQLResult
from app.visualization.schemas import ChartSpec


def validate_chart(spec: ChartSpec, result: SQLResult) -> None:

    if spec.x_column not in result.columns:
        raise ValueError("Invalid X column")

    if spec.chart_type == "heatmap":
        if spec.y_column not in result.columns:
            raise ValueError("Invalid Y column")
        if spec.z_column not in result.columns:
            raise ValueError("Invalid Z column")
        numeric_column = spec.z_column
    elif spec.chart_type in ("histogram", "box"):
        numeric_column = spec.x_column
    else:
        if spec.y_column not in result.columns:
            raise ValueError("Invalid Y column")
        numeric_column = spec.y_column

    if not result.rows:
        raise ValueError("No data available")

    for row in result.rows:
        if spec.chart_type == "heatmap" and (
            row.get(spec.x_column) is None or row.get(spec.y_column) is None
        ):
            raise ValueError("Heatmap coordinates cannot be null")

        value = row.get(numeric_column)

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float, Decimal))
            or not isfinite(value)
        ):
            raise ValueError(f"Column {numeric_column} must contain numeric values")

    if spec.chart_type == "pie":
        values = [row[spec.y_column] for row in result.rows]

        if any(value < 0 for value in values):
            raise ValueError("Pie chart cannot contain negative values")

        if not any(value > 0 for value in values):
            raise ValueError("Pie chart total cannot be zero")
