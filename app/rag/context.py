from langchain_core.documents import Document


def format_knowledge_context(
    results: list[tuple[Document, float]],
) -> str:

    return "\n\n".join(
        f"Source: {doc.metadata['source']}\n"
        f"Section: {doc.metadata.get('section', '')}\n"
        f"{doc.page_content}"
        for doc, _ in results
    )
