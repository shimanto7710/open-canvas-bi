import plotly.graph_objects as go

from app.text_to_sql.schemas import SQLResult
from app.visualization.schemas import ChartSpec
from app.visualization.validator import validate_chart


def render_chart(spec: ChartSpec, result: SQLResult) -> go.Figure:

    validate_chart(spec, result)

    x = [row[spec.x_column] for row in result.rows]
    y = (
        [row[spec.y_column] for row in result.rows]
        if spec.chart_type not in ("histogram", "box")
        else []
    )

    if spec.chart_type == "bar":
        trace = go.Bar(x=x, y=y)
    elif spec.chart_type == "line":
        trace = go.Scatter(x=x, y=y, mode="lines+markers")
    elif spec.chart_type == "scatter":
        trace = go.Scatter(x=x, y=y, mode="markers")
    elif spec.chart_type == "pie":
        trace = go.Pie(labels=x, values=y)
    elif spec.chart_type == "histogram":
        trace = go.Histogram(x=x)
    elif spec.chart_type == "box":
        trace = go.Box(x=x, boxpoints="outliers")
    elif spec.chart_type == "heatmap":
        x_labels = list(dict.fromkeys(x))
        y_labels = list(dict.fromkeys(y))
        pairs = list(zip(x, y, strict=True))

        if len(set(pairs)) != len(pairs):
            raise ValueError("Duplicate heatmap coordinates")

        values = {
            (row[spec.x_column], row[spec.y_column]): row[spec.z_column]
            for row in result.rows
        }
        z = [[values.get((x_val, y_val)) for x_val in x_labels] for y_val in y_labels]
        trace = go.Heatmap(
            x=x_labels,
            y=y_labels,
            z=z,
            colorscale="Blues",
            hoverongaps=False,
            colorbar={"title": spec.z_column},
        )
    else:
        raise ValueError("Unsupported chart type")

    figure = go.Figure(data=[trace])
    figure.update_layout(title=spec.title)

    if spec.chart_type == "histogram":
        figure.update_layout(xaxis_title=spec.x_column, yaxis_title="Frequency")
    elif spec.chart_type == "box":
        figure.update_layout(xaxis_title=spec.x_column)
    elif spec.chart_type != "pie":
        figure.update_layout(
            xaxis_title=spec.x_column,
            yaxis_title=spec.y_column,
        )

    return figure
