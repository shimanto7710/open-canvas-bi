from typing import NotRequired

from langgraph.graph import MessagesState

from app.agent.schemas import PlannedSQLAnalysisResult
from app.visualization.schemas import ChartSpec


class AnalystState(MessagesState):
    knowledge_context: NotRequired[str]
    chart_spec: NotRequired[ChartSpec | None]
    sql_attempts: NotRequired[int]
    error: NotRequired[str | None]
    analysis: NotRequired[PlannedSQLAnalysisResult]
    summary: NotRequired[dict | None]
