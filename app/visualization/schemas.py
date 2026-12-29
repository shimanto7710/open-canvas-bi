from typing import Literal

from pydantic import BaseModel, Field


class ChartSpec(BaseModel):
    chart_type: Literal["bar", "line", "pie", "scatter", "histogram", "box", "heatmap"]

    title: str = Field(min_length=1)

    x_column: str
    y_column: str | None = None
    z_column: str | None = None
