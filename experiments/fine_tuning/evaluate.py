"""Score saved MLX predictions with the existing PostgreSQL application."""

import argparse
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean

from app.agent.schemas import SQLPlan
from app.agent.validator import validate_plan
from app.analytics.calculations import summarize_column
from app.text_to_sql.executor import execute_sql
from app.text_to_sql.schemas import SQLResult


def normalize(value):
    if isinstance(value, bool):
        return ("boolean", value)
    if isinstance(value, (int, float, Decimal, str)):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return value
    return value


def compare_data(expected: SQLResult, actual: SQLResult, *, ordered: bool) -> bool:
    """Compare values by SELECT position, ignoring aliases and preserving duplicates."""

    def rows(result):
        return [
            tuple(normalize(row[column]) for column in result.columns)
            for row in result.rows
        ]

    expected_rows, actual_rows = rows(expected), rows(actual)
    if len(expected.columns) != len(actual.columns):
        return False
    return (
        expected_rows == actual_rows
        if ordered
        else Counter(expected_rows) == Counter(actual_rows)
    )


def column_position(column: str | None, result: SQLResult) -> int | None:
    return None if column is None else result.columns.index(column)


def check_plan(
    expected: SQLPlan, actual: SQLPlan, target: SQLResult, result: SQLResult
) -> bool:
    if expected.operation != actual.operation:
        return False
    if column_position(expected.summary_column, target) != column_position(
        actual.summary_column, result
    ):
        return False
    if expected.chart_spec is None or actual.chart_spec is None:
        return expected.chart_spec is None and actual.chart_spec is None
    if expected.chart_spec.chart_type != actual.chart_spec.chart_type:
        return False
    return all(
        column_position(getattr(expected.chart_spec, field), target)
        == column_position(getattr(actual.chart_spec, field), result)
        for field in ("x_column", "y_column", "z_column")
    )


def evaluate(predictions: list[dict]) -> dict:
    cases = []
    for item in predictions:
        question = item["question"].split("User question:")[-1].strip()
        case = {"question": question, "passed": False, "error": None}
        try:
            expected = SQLPlan.model_validate_json(item["expected"])
            generated = SQLPlan.model_validate_json(item["generated"])
            target = execute_sql(expected.query)
            actual = execute_sql(generated.query)
            validate_plan(expected, target)
            validate_plan(generated, actual)
            if expected.summary_column is not None:
                summarize_column(target, expected.summary_column)
            if generated.summary_column is not None:
                summarize_column(actual, generated.summary_column)
            case["data_correct"] = compare_data(
                target, actual, ordered="ORDER BY" in expected.query.upper()
            )
            case["plan_correct"] = check_plan(expected, generated, target, actual)
            case["passed"] = case["data_correct"] and case["plan_correct"]
        except Exception as error:  # noqa: BLE001 - record each failed prediction, then continue
            case["error"] = f"{type(error).__name__}: {str(error).splitlines()[0]}"
        cases.append(case)
        status = "PASS" if case["passed"] else "FAIL"
        print(f"{status}: {question}")
        if case["error"]:
            print("  ", case["error"])
        elif not case["passed"]:
            print(
                f"   data_correct={case['data_correct']}; plan_correct={case['plan_correct']}"
            )

    total = len(cases)
    if not total:
        raise ValueError("Prediction file is empty")
    passed = sum(case["passed"] for case in cases)
    return {
        "passed": passed,
        "total": total,
        "accuracy": 100 * passed / total,
        "mean_duration_seconds": mean(item["duration"] for item in predictions),
        "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
    report = evaluate(predictions)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        f"\nAccuracy: {report['passed']}/{report['total']} ({report['accuracy']:.2f}%)"
    )
    print(f"Mean generation time: {report['mean_duration_seconds']:.2f} s")


if __name__ == "__main__":
    main()
