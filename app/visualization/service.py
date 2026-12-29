from app.rag.context import format_knowledge_context
from app.rag.service import retrieve_knowledge
from app.text_to_sql.service import analyze_question
from app.visualization.renderer import render_chart
from app.visualization.selector import select_chart


def generate_chart(question, vector_store, bm25_index, chunks):

    retrieved = retrieve_knowledge(vector_store, bm25_index, chunks, question, k=3)

    context = format_knowledge_context(retrieved)

    analysis = analyze_question(question, knowledge_context=context)

    spec = select_chart(question, analysis.evidence)

    return render_chart(spec, analysis.evidence)
