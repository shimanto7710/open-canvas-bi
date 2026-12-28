from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter


def chunk_documents(documents: list[Document]) -> list[Document]:
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "title"),
            ("##", "section"),
        ],
        strip_headers=False,
    )

    chunks = []

    for document in documents:
        sections = splitter.split_text(document.page_content)

        for section in sections:
            section.metadata.update(document.metadata)
            chunks.append(section)

    return chunks
