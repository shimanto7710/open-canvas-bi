from langchain_core.documents import Document
from langchain_postgres import PGVectorStore


def retrieve_documents(
    vector_store: PGVectorStore,
    query: str,
    k: int = 3,
) -> list[tuple[Document, float]]:

    return vector_store.similarity_search_with_score(
        query,
        k=k,
    )
