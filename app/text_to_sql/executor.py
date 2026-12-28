from app.database.connection import create_analytics_engine
from app.text_to_sql.schemas import SQLResult
from app.text_to_sql.validator import validate_sql


def execute_sql(query: str) -> SQLResult:
    statement = validate_sql(query)
    safe_sql = statement.sql(dialect="postgres")

    engine = create_analytics_engine()

    try:
        with engine.begin() as connection:
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")
            connection.exec_driver_sql("SET LOCAL statement_timeout = '5s'")
            connection.exec_driver_sql(
                "SET LOCAL search_path = pg_catalog, public, pg_temp"
            )

            result = connection.exec_driver_sql(
                safe_sql, execution_options={"no_parameters": True}
            )
            columns = list(result.keys())
            rows = [dict(row) for row in result.mappings()]

            return SQLResult(
                executed_sql=safe_sql,
                columns=columns,
                rows=rows,
                row_count=len(rows),
            )
    finally:
        engine.dispose()
