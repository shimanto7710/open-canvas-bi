import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError, TokenError

from app.text_to_sql.schema import BUSINESS_TABLES

ALLOWED_FUNCTIONS = {
    "AND",
    "OR",
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ROUND",
    "ABS",
    "COALESCE",
    "NULLIF",
    "CAST",
    "EXTRACT",
    "TIMESTAMP_TRUNC",
    "CASE",
    "IF",
    "LOWER",
    "UPPER",
}

MAX_ROWS = 1000


def validate_sql(query: str) -> exp.Select:
    try:
        statements = sqlglot.parse(query, read="postgres")
    except (ParseError, TokenError) as error:
        raise SQLValidationError("Invalid SQL syntax.") from error

    if len(statements) != 1:
        # raise ValueError("Only one SQL statement is allowed")
        raise SQLValidationError("Only one SQL statement is allowed")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise SQLValidationError("Only SELECT queries are allowed")
        # raise ValueError("Only SELECT queries are allowed")

    for node in statement.walk():
        if isinstance(node, (exp.DML, exp.DDL, exp.Into, exp.Lock)):
            # raise ValueError("Unsafe SQL operation detected")
            raise SQLValidationError("Unsafe SQL operation detected")

    # New: Validate table and schema access
    for table in statement.find_all(exp.Table):
        if table.name not in BUSINESS_TABLES:
            # raise ValueError(f"Unauthorized table: {table.name}")
            raise SQLValidationError(f"Unauthorized table: {table.name}")

        if table.db not in ("", "public") or table.catalog:
            # raise ValueError("Unauthorized schema")
            raise SQLValidationError("Unauthorized schema")

    for function in statement.find_all(exp.Func):
        if function.sql_name() not in ALLOWED_FUNCTIONS:
            # raise ValueError(f"Unauthorized function: {function.sql_name()}")
            raise SQLValidationError(f"Unauthorized function: {function.sql_name()}")

    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(MAX_ROWS)
    else:
        count = limit.expression

        if not isinstance(count, exp.Literal) or not count.is_int:
            # raise ValueError("Only one SQL statement is allowed")
            raise SQLValidationError("Invalid query limit")

        statement = statement.limit(min(int(count.this), MAX_ROWS))

    return statement


class SQLValidationError(ValueError):
    pass
