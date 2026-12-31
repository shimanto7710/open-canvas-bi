from app.agent.schemas import SQLPlan
from app.core.config import LLMSettings
from app.llm.provider import create_chat_model, invoke_model
from app.text_to_sql.prompts import build_sql_messages
from app.text_to_sql.schemas import SQLQuery


def generate_sql(
    question: str,
    schema: dict,
    knowledge_context: str = "",
) -> str:

    model = create_chat_model(LLMSettings())
    structured_model = model.with_structured_output(SQLQuery)

    messages = build_sql_messages(question, schema, knowledge_context)

    response = invoke_model(structured_model, messages)
    print(response)
    return response.query


def generate_sql_plan(
    question: str,
    schema: dict,
    knowledge_context: str = "",
    *,
    previous_plan: SQLPlan | None = None,
    feedback: str | None = None,
) -> SQLPlan:

    model = create_chat_model(LLMSettings())
    structured_model = model.with_structured_output(SQLPlan)

    messages = build_sql_messages(question, schema, knowledge_context)

    messages[0] = (
        "system",
        messages[0][1]
        + """
        Execution planning rules:
        - Retrieve the data needed for the requested operations.
        - Select operation from the original question, not retrieved examples:
          data = SQL results only (including simple counts and totals);
          summary = requested statistics across observations;
          chart = requested visualization; both = requested statistics and chart.
        - For data or chart, summary_column must be null. For summary or both,
          summary_column must name the numeric observations in the SQL result.
        - For requested statistics across observations, return those observations
          in SQL and let Python calculate the statistics. Do not use MEDIAN()
          or calculate the final mean/median in SQL in this case.
          Group-level aggregates, such as COUNT(*) per month, are allowed.
        - Give computed SQL output columns explicit aliases. summary_column
          and every chart column must exactly match a final SELECT output column.
        - For data or summary, chart_spec must be null. For chart or both,
          provide the requested chart specification.
        - For chronological monthly trends and monthly observations across years,
          group by DATE_TRUNC('month', timestamp_column) using the actual timestamp
          column from the schema, and order by month. Group by month number only
          when the question explicitly asks for a month-of-year comparison.
        - Ignore irrelevant retrieved business definitions. Do not introduce
          unrelated metrics, tables or filters.

        Examples (adapt to the actual question and schema):
        Question: How many products are there?
        Correct output:
        {
          "query": "SELECT COUNT(*) AS product_count FROM products",
          "operation": "data",
          "summary_column": null,
          "chart_spec": null
        }
        The SQL count is already the answer. Do not summarize it again.

        Question: Calculate the mean and median of daily order counts.
        Correct output:
        {
          "query": "SELECT DATE_TRUNC('day', order_purchase_timestamp) AS day, COUNT(*) AS order_count FROM orders GROUP BY day ORDER BY day",
          "operation": "summary",
          "summary_column": "order_count",
          "chart_spec": null
        }
        SQL returns one count per day. Python calculates the requested statistics.

        Question: Show orders by status as a bar chart.
        Correct output:
        {
          "query": "SELECT order_status, COUNT(*) AS order_count FROM orders GROUP BY order_status",
          "operation": "chart",
          "summary_column": null,
          "chart_spec": {
            "chart_type": "bar",
            "title": "Orders by status",
            "x_column": "order_status",
            "y_column": "order_count",
            "z_column": null
          }
        }
        The question requests a chart, not summary statistics.

        Question: Show daily order counts as a line chart and calculate the average.
        Correct output:
        {
          "query": "SELECT DATE_TRUNC('day', order_purchase_timestamp) AS day, COUNT(*) AS order_count FROM orders GROUP BY day ORDER BY day",
          "operation": "both",
          "summary_column": "order_count",
          "chart_spec": {
            "chart_type": "line",
            "title": "Daily order counts",
            "x_column": "day",
            "y_column": "order_count",
            "z_column": null
          }
        }
        Both operations are requested. Preserve both fields and use operation both.
        """,
    )

    if previous_plan is not None and feedback:
        messages.extend(
            [
                ("assistant", previous_plan.model_dump_json()),
                (
                    "human",
                    (
                        f"Previous execution plan failed: {feedback}\n"
                        "Correct the plan while preserving the original question "
                        "and all schema and validation rules.\n"
                        "If the original question requests both statistics and a chart, "
                        "set operation to 'both' and preserve both requested operations "
                        "rather than removing either to satisfy validation."
                    ),
                ),
            ]
        )

    return invoke_model(structured_model, messages)


# def generate_sql(
#     question: str,
#     schema: dict,
#     feedback: str | None = None,
# ) -> str:
#     model = create_chat_model(LLMSettings())
#     structured_model = model.with_structured_output(SQLQuery)

#     messages = build_sql_messages(question, schema, feedback)
#     response = invoke_model(structured_model, messages)

#     return response.query
