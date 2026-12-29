from app.core.config import LLMSettings
from app.llm.provider import create_chat_model, invoke_model
from app.text_to_sql.schemas import SQLResult
from app.visualization.schemas import ChartSpec


def select_chart(question: str, result: SQLResult) -> ChartSpec:

    model = create_chat_model(LLMSettings())
    structured_model = model.with_structured_output(ChartSpec)

    messages = [
        (
            "system",
            """
            You are a business intelligence visualization expert.

            Rules:
            - Choose an appropriate chart type.
            - Respect the user's requested chart type.
            - Use only the available column names.
            - Never invent data or columns.
            - Use bar charts for comparisons.
            - Use line charts for trends.
            - Use pie charts for proportions.
            - Use scatter charts for relationships.
            - Use histograms to show numerical distributions.
            - Use box plots to show spread, median and outliers.
            - Use heatmaps to compare numerical values across two dimensions.
            - For heatmaps, provide x_column, y_column, and numeric z_column.
            - For other chart types, set z_column to null.
            - For histogram and box plots, use one numeric x_column
              and set y_column to null.
            - For other chart types, provide both x_column and y_column.
            """,
        ),
        (
            "human",
            (
                f"Question: {question}\n"
                f"Available columns: {result.columns}\n"
                f"Sample data: {result.rows[:3]}"
            ),
        ),
    ]

    return invoke_model(structured_model, messages)
