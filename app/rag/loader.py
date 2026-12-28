from pathlib import Path

from langchain_core.documents import Document


def load_documents() -> list[Document]:
    sources = {
        "docs/database_schema.md": "schema",
        "docs/knowledge/business_metrics.md": "metric",
    }

    return [
        Document(
            page_content=Path(path).read_text(encoding="utf-8"),
            metadata={
                "source": path,
                "document_type": document_type,
            },
        )
        for path, document_type in sources.items()
    ]
