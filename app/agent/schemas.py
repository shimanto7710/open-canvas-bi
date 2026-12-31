from typing import Literal

from pydantic import Field

from app.text_to_sql.schemas import SQLAnalysisResult, SQLQuery
from app.visualization.schemas import ChartSpec


class SQLPlan(SQLQuery):
    operation: Literal["data", "summary", "chart", "both"] = Field(
        description=(
            "Operation explicitly requested by the user after SQL retrieval: "
            "data for SQL results only, summary for statistics across observations, "
            "chart for visualization, both for statistics and visualization. "
            "A simple count or total is data."
        ),
    )
    summary_column: str | None = Field(
        description="SQL output column for summary or both; null for data or chart.",
    )
    chart_spec: ChartSpec | None = Field(
        description="Chart specification for chart or both; null for data or summary.",
    )


class PlannedSQLAnalysisResult(SQLAnalysisResult):
    plan: SQLPlan
