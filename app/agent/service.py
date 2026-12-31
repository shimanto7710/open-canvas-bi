import pandas as pd
from IPython.display import display
from langchain_core.messages import HumanMessage

from app.visualization.renderer import render_chart


def run_analysis(graph, question: str) -> dict:

    state = graph.invoke({"messages": [HumanMessage(content=question)]})

    analysis = state["analysis"]

    return {
        "question": question,
        "sql": analysis.generated_sql,
        "evidence": analysis.evidence,
        "summary": state.get("summary"),
        "chart_spec": state.get("chart_spec"),
    }


def display_result(result: dict) -> None:

    print("Question:", result["question"])

    evidence = result["evidence"]

    print("\nResult:")
    display(pd.DataFrame(evidence.rows))

    if result.get("summary") is not None:
        print("\nSummary Statistics:")
        display(pd.DataFrame([result["summary"]]))

    if result.get("chart_spec") is not None:
        render_chart(
            result["chart_spec"],
            evidence,
        ).show()
