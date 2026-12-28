from langchain_core.documents import Document
from sentence_transformers import CrossEncoder


def create_reranker() -> CrossEncoder:
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")


def rerank_documents(
    model: CrossEncoder,
    query: str,
    documents: list[Document],
    k: int = 3,
) -> list[tuple[Document, float]]:

    if not documents:
        return []

    pairs = [(query, doc.page_content) for doc in documents]

    scores = model.predict(pairs)

    ranked = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True,
    )

    return [(doc, float(score)) for doc, score in ranked[:k]]
