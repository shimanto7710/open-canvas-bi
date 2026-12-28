import re

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def create_bm25_index(chunks: list[Document]) -> BM25Okapi:
    corpus = [tokenize(chunk.page_content) for chunk in chunks]

    return BM25Okapi(corpus)


def retrieve_bm25(
    index: BM25Okapi,
    chunks: list[Document],
    query: str,
    k: int = 3,
) -> list[Document]:

    return index.get_top_n(
        tokenize(query),
        chunks,
        n=k,
    )
