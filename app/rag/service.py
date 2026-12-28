from app.rag.hybrid import retrieve_hybrid


def retrieve_knowledge(
    vector_store,
    bm25_index,
    chunks,
    query,
    k=3,
    *,
    reranker=None,
):
    if reranker is None:
        return retrieve_hybrid(vector_store, bm25_index, chunks, query, k=k)

    from app.rag.reranker import rerank_documents

    candidates = retrieve_hybrid(vector_store, bm25_index, chunks, query, k=max(5, k))

    return rerank_documents(
        reranker,
        query,
        [doc for doc, score in candidates],
        k=k,
    )
