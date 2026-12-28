from langchain_postgres import PGEngine, PGVectorStore

from app.core.config import ApplicationDatabaseSettings, EmbeddingSettings
from app.database.connection import create_database_url
from app.rag.embeddings import create_embedding_model


def create_pg_engine() -> PGEngine:
    return PGEngine.from_connection_string(
        url=create_database_url(ApplicationDatabaseSettings())
    )


def create_vector_store(engine: PGEngine) -> PGVectorStore:
    return PGVectorStore.create_sync(
        engine=engine,
        table_name="document_chunks",
        schema_name="knowledge",
        embedding_service=create_embedding_model(EmbeddingSettings()),
    )
