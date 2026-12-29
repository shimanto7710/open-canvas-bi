from decimal import Decimal
from statistics import correlation, mean, median, pstdev

from app.text_to_sql.schemas import SQLResult


def summarize_column(result: SQLResult, column: str) -> dict:

    if column not in result.columns:
        raise ValueError("Invalid column")

    values = []

    for row in result.rows:
        value = row[column]

        if value is None:
            continue

        if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
            raise TypeError("Column must contain numeric values")

        number = Decimal(str(value))

        if not number.is_finite():
            raise ValueError("Invalid numeric value")

        values.append(number)

    if not values:
        raise ValueError("No numeric data available")

    return {
        "count": len(values),
        "sum": sum(values),
        "mean": sum(values) / len(values),
        "median": median(values),
        "min": min(values),
        "max": max(values),
    }


def calculate_percentage(part, total) -> Decimal:

    part = Decimal(str(part))
    total = Decimal(str(total))

    if not part.is_finite() or not total.is_finite():
        raise ValueError("Invalid numeric value")

    if total <= 0:
        raise ValueError("Total must be positive")

    return (part / total) * 100


def calculate_growth(previous, current) -> Decimal:

    previous = Decimal(str(previous))
    current = Decimal(str(current))

    return calculate_percentage(
        current - previous,
        previous,
    )


def calculate_correlation(
    result: SQLResult,
    x_column: str,
    y_column: str,
) -> float:

    if x_column not in result.columns or y_column not in result.columns:
        raise ValueError("Invalid column")

    pairs = [
        (float(row[x_column]), float(row[y_column]))
        for row in result.rows
        if row[x_column] is not None and row[y_column] is not None
    ]

    if len(pairs) < 2:
        raise ValueError("Insufficient data")

    x, y = zip(*pairs)

    return correlation(x, y)


def detect_anomalies(
    result: SQLResult,
    column: str,
    threshold: float = 3.0,
) -> list[dict]:

    if column not in result.columns:
        raise ValueError("Invalid column")

    rows = [row for row in result.rows if row[column] is not None]

    values = [float(row[column]) for row in rows]

    if len(values) < 2:
        return []

    average = mean(values)
    std = pstdev(values)

    if std == 0:
        return []

    anomalies = []

    for row, value in zip(rows, values):
        z_score = (value - average) / std

        if abs(z_score) >= threshold:
            anomalies.append(
                {
                    "row": row,
                    "z_score": z_score,
                }
            )

    return anomalies
