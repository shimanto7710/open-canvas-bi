from sqlalchemy.exc import DBAPIError

from app.database.connection import create_analytics_engine
from app.text_to_sql.executor import execute_sql
from app.text_to_sql.generator import generate_sql
from app.text_to_sql.schema import discover_schema
from app.text_to_sql.schemas import SQLAnalysisResult


class SQLAnalysisError(RuntimeError):
    pass


SQL_ERROR_MESSAGES = {
    "42703": "Requested column does not exist.",
    "42P01": "Requested table does not exist.",
    "42883": "Unsupported database function.",
    "42702": "Ambiguous column reference.",
    "42601": "Invalid SQL syntax.",
    "42501": "Permission denied.",
    "57014": "Query was canceled or timed out.",
}


def analyze_question(
    question: str,
    knowledge_context: str = "",
) -> SQLAnalysisResult:
    engine = create_analytics_engine()

    try:
        schema = discover_schema(engine)
    finally:
        engine.dispose()

    query = generate_sql(question, schema, knowledge_context)

    try:
        results = execute_sql(query)
    except DBAPIError as error:
        code = getattr(error.orig, "sqlstate", None)

        message = SQL_ERROR_MESSAGES.get(code, "Database query failed.")

        raise SQLAnalysisError(message) from error

    return SQLAnalysisResult(
        question=question,
        generated_sql=query,
        evidence=results,
    )
