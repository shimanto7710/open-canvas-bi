from app.rag.chunker import chunk_documents
from app.rag.loader import load_documents
from app.rag.vector_store import PGVectorStore


def ingest_documents(vector_store: PGVectorStore) -> int:
    documents = load_documents()
    chunks = chunk_documents(documents)

    ids = vector_store.add_documents(chunks)

    return len(ids)
