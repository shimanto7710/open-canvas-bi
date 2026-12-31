from app.agent.schemas import SQLPlan
from app.text_to_sql.schemas import SQLResult
from app.visualization.validator import validate_chart


class PlanValidationError(ValueError):
    pass


def validate_plan(plan: SQLPlan, result: SQLResult) -> None:

    requires_summary = plan.operation in ("summary", "both")
    requires_chart = plan.operation in ("chart", "both")

    if requires_summary != (plan.summary_column is not None):
        raise PlanValidationError(
            f"Operation '{plan.operation}' requires summary_column to be "
            f"{'a result column' if requires_summary else 'null'}. "
            "Choose the operation requested by the original question."
        )

    if requires_chart != (plan.chart_spec is not None):
        raise PlanValidationError(
            f"Operation '{plan.operation}' requires chart_spec to be "
            f"{'a chart specification' if requires_chart else 'null'}. "
            "Choose the operation requested by the original question."
        )

    if plan.summary_column is not None and plan.summary_column not in result.columns:
        raise PlanValidationError(
            f"Invalid summary column: {plan.summary_column}. "
            f"Available columns: {result.columns}"
        )

    if plan.chart_spec is not None:
        try:
            validate_chart(plan.chart_spec, result)

        except ValueError as error:
            raise PlanValidationError(str(error)) from error
