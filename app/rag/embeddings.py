from langchain_ollama import OllamaEmbeddings

from app.core.config import EmbeddingSettings


class NomicEmbeddings(OllamaEmbeddings):
    def embed_documents(self, texts: list[str]):
        return super().embed_documents([f"search_document: {text}" for text in texts])

    def embed_query(self, text: str):
        return super().embed_documents([f"search_query: {text}"])[0]

    async def aembed_documents(self, texts: list[str]):
        return await super().aembed_documents(
            [f"search_document: {text}" for text in texts]
        )

    async def aembed_query(self, text: str):
        return (await super().aembed_documents([f"search_query: {text}"]))[0]


def create_embedding_model(
    settings: EmbeddingSettings,
) -> OllamaEmbeddings:

    return NomicEmbeddings(
        model=settings.ollama_embedding_model,
        base_url=settings.ollama_base_url,
    )
