import pytest

from app.text_to_sql.validator import (
    SQLValidationError,
    validate_sql,
)


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM orders",
        "DROP TABLE orders",
        "SELECT * FROM orders; SELECT * FROM customers",
        "SELECT * FROM pg_catalog.pg_tables",
        "SELECT * FROM private.orders",
        "SELECT pg_sleep(1)",
        "SELECT * INTO copied_orders FROM orders",
        "SELECT * FROM orders FOR UPDATE",
        "SELECT FROM",
        "SELECT 'unclosed",
        "SELECT * FROM orders LIMIT -1",
    ],
)
def test_reject_unsafe_sql(query):
    with pytest.raises(SQLValidationError):
        validate_sql(query)


@pytest.mark.parametrize(
    "query, expected_limit",
    [
        ("SELECT * FROM orders", 1000),
        ("SELECT * FROM orders LIMIT 5000", 1000),
        ("SELECT * FROM orders LIMIT 10", 10),
    ],
)
def test_query_limit(query, expected_limit):
    statement = validate_sql(query)

    assert int(statement.args["limit"].expression.this) == expected_limit
