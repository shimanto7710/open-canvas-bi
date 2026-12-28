import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.text_to_sql.service import analyze_question


def normalize_value(value):
    if isinstance(value, bool):
        return ("boolean", value)
    if isinstance(value, (int, float, Decimal, str)):
        try:
            return Decimal(str(value))
        except InvalidOperation:
            return value
    return value


def normalize_rows(rows):
    return [tuple(normalize_value(value) for value in row) for row in rows]


def compare_result(actual_rows, expected, ordered=False):
    expected_rows = expected if isinstance(expected, list) else [[expected]]
    actual = normalize_rows(actual_rows)
    target = normalize_rows(expected_rows)

    if ordered:
        return actual == target

    # A multiset comparison ignores row order but preserves duplicate rows.
    return Counter(actual) == Counter(target)


def main():
    path = Path("tests/fixtures/sql_benchmarks.json")
    benchmarks = json.loads(path.read_text())
    passed = 0

    for benchmark in benchmarks:
        question = benchmark["question"]
        expected = benchmark["expected"]

        try:
            result = analyze_question(question)
            evidence = result.evidence
            rows = [
                [row[column] for column in evidence.columns] for row in evidence.rows
            ]

            correct = compare_result(rows, expected, benchmark.get("ordered", False))
            if correct:
                passed += 1

            status = "PASS" if correct else "FAIL"
            print(f"{status}: {question}")
            print("Generated SQL:", result.generated_sql)
            print("Executed SQL:", evidence.executed_sql)
            print(f"Expected: {expected}, Actual: {rows}")

        # Record unexpected failures without interrupting the remaining cases.
        except Exception as error:  # noqa: BLE001
            print(f"FAIL: {question} — {error}")
            original_error = error.__cause__
            print("Failed SQL:", getattr(original_error, "statement", None))
            print("Original error:", getattr(original_error, "orig", None))

        print("-" * 50)

    accuracy = passed / len(benchmarks) * 100
    print(f"\nAccuracy: {passed}/{len(benchmarks)} ({accuracy:.2f}%)")


if __name__ == "__main__":
    main()
