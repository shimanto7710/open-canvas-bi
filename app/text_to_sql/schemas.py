from typing import Any

from pydantic import BaseModel, Field


class SQLQuery(BaseModel):
    query: str = Field(
        min_length=1,
        description="A single PostgreSQL SELECT statement",
    )


class SQLResult(BaseModel):
    executed_sql: str
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int


class SQLAnalysisResult(BaseModel):
    question: str
    generated_sql: str
    evidence: SQLResult
