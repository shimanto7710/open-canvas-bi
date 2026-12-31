from sqlalchemy.exc import DBAPIError

from app.agent.schemas import PlannedSQLAnalysisResult
from app.agent.validator import PlanValidationError, validate_plan
from app.database.connection import create_analytics_engine
from app.text_to_sql.executor import execute_sql
from app.text_to_sql.generator import generate_sql, generate_sql_plan
from app.text_to_sql.schema import discover_schema
from app.text_to_sql.schemas import SQLAnalysisResult
from app.text_to_sql.validator import SQLValidationError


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
    *,
    with_plan: bool = False,
) -> SQLAnalysisResult:
    engine = create_analytics_engine()

    try:
        schema = discover_schema(engine)
    finally:
        engine.dispose()

    plan = None

    if with_plan:
        return analyze_with_plan(question, schema, knowledge_context)

    query = generate_sql(question, schema, knowledge_context)

    try:
        results = execute_sql(query)
    except DBAPIError as error:
        code = getattr(error.orig, "sqlstate", None)

        message = SQL_ERROR_MESSAGES.get(code, "Database query failed.")

        raise SQLAnalysisError(message) from error

    if plan is not None:
        validate_plan(plan, results)

        return PlannedSQLAnalysisResult(
            question=question,
            generated_sql=query,
            evidence=results,
            plan=plan,
        )
    return SQLAnalysisResult(
        question=question,
        generated_sql=query,
        evidence=results,
    )


def analyze_with_plan(
    question: str,
    schema: dict,
    knowledge_context: str,
) -> PlannedSQLAnalysisResult:

    plan = None
    feedback = None

    for attempt in range(3):
        plan = generate_sql_plan(
            question,
            schema,
            knowledge_context,
            previous_plan=plan,
            feedback=feedback,
        )

        try:
            results = execute_sql(plan.query)
            validate_plan(plan, results)

            return PlannedSQLAnalysisResult(
                question=question,
                generated_sql=plan.query,
                evidence=results,
                plan=plan,
            )

        except (SQLValidationError, PlanValidationError) as error:
            if attempt == 2:
                raise

            feedback = str(error)

            if "Unauthorized function: MEDIAN" in feedback:
                feedback += (
                    "\nPostgreSQL does not support MEDIAN() as a built-in aggregate."
                    "\nDo not calculate the requested mean or median in SQL."
                    "\nReturn the underlying numeric observations with an explicit alias."
                    "\nSet summary_column to that alias."
                    "\nPython will calculate the mean and median."
                )

            print(f"Attempt {attempt + 1} failed: {feedback}")
