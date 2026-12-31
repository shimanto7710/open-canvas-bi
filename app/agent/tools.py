from app.agent.state import AnalystState
from app.rag.context import format_knowledge_context
from app.rag.service import retrieve_knowledge
from app.text_to_sql.service import analyze_question
from app.visualization.validator import validate_chart


def create_knowledge_tool(vector_store, bm25_index, chunks):

    def search_knowledge(question: str) -> str:
        """Retrieve relevant business definitions, metrics,
        database schema and relationships."""

        results = retrieve_knowledge(
            vector_store,
            bm25_index,
            chunks,
            question,
            k=3,
        )

        return format_knowledge_context(results)

    return search_knowledge


def create_sql_tool(knowledge_tool):

    def analyze_data(state: AnalystState) -> dict:
        """Retrieve business data using validated read-only SQL."""

        question = state["messages"][-1].content

        context = knowledge_tool(question)

        result = analyze_question(
            question,
            knowledge_context=context,
            with_plan=True,
        )

        return {
            "knowledge_context": context,
            "analysis": result,
            "chart_spec": None,
        }

    return analyze_data


from app.analytics.calculations import summarize_column


def summarize_data(state: AnalystState) -> dict:

    analysis = state["analysis"]

    summary = summarize_column(
        analysis.evidence,
        analysis.plan.summary_column,
    )

    return {"summary": summary}


def visualize_data(state: AnalystState) -> dict:

    analysis = state["analysis"]
    spec = analysis.plan.chart_spec

    if spec is None:
        return {"chart_spec": None}

    validate_chart(spec, analysis.evidence)

    return {"chart_spec": spec}
