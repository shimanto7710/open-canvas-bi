from langchain_core.documents import Document


def reciprocal_rank_fusion(
    rankings: list[list[Document]],
    k: int = 3,
    rrf_k: int = 60,
) -> list[tuple[Document, float]]:

    scores = {}
    documents = {}

    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            key = (
                doc.metadata["source"],
                doc.metadata.get("section", ""),
            )

            documents[key] = doc
            scores[key] = scores.get(key, 0) + (1 / (rrf_k + rank))

    ranked = sorted(scores, key=scores.get, reverse=True)

    return [(documents[key], scores[key]) for key in ranked[:k]]


from app.rag.bm25 import retrieve_bm25
from app.rag.retriever import retrieve_documents


def retrieve_hybrid(
    vector_store,
    bm25_index,
    chunks,
    query,
    k=3,
):
    dense = retrieve_documents(vector_store, query, k=5)
    sparse = retrieve_bm25(bm25_index, chunks, query, k=5)

    return reciprocal_rank_fusion(
        [
            [doc for doc, score in dense],
            sparse,
        ],
        k=k,
    )
