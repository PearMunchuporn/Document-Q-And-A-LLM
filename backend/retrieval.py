import re
import uuid
from dataclasses import dataclass

import chromadb
from pythainlp.tokenize import word_tokenize
from rank_bm25 import BM25Okapi

from llm import post

EMBED_MODEL = "bge-m3"


_client = chromadb.Client()


def embed(text: str) -> list[float]:
    """Turn text into a list of numbers that represents its meaning."""
    reply = post("/api/embed", {"model": EMBED_MODEL, "input": text})
    return reply["embeddings"][0]


def tokenize(text: str) -> list[str]:
    """Split text into lowercase words (Thai and English) for BM25."""
    words = word_tokenize(text.lower(), engine="newmm", keep_whitespace=False)
    return [w for w in words if re.search(r"\w", w)]  # drop punctuation


@dataclass
class Index:
    """Everything needed to search one uploaded document."""
    pages: list[dict]
    collection: object
    bm25: BM25Okapi


def build_index(pages: list[dict]) -> Index:
    """Embed every page and build both search indexes."""
    if not pages:
        raise ValueError("No readable text found in this PDF")

    # A unique name per document, so uploads never collide.
    collection = _client.create_collection(f"doc_{uuid.uuid4().hex}")
    for p in pages:
        collection.add(
            ids=[f"page-{p['page']}"],
            documents=[p["text"]],
            embeddings=[embed(p["text"])],
            metadatas=[{"page": p["page"]}],
        )
    bm25 = BM25Okapi([tokenize(p["text"]) for p in pages])
    return Index(pages=pages, collection=collection, bm25=bm25)


def search(index: Index, question: str, k: int = 2) -> list[dict]:
    """Hybrid search: rank pages by meaning and by keywords, then merge."""
    n = len(index.pages)

    # Ranking 1: by meaning (embeddings)
    result = index.collection.query(query_embeddings=[embed(question)], n_results=n)
    by_meaning = [m["page"] for m in result["metadatas"][0]]

    # Ranking 2: by keywords (BM25)
    scores = index.bm25.get_scores(tokenize(question))
    order = sorted(range(n), key=lambda i: scores[i], reverse=True)
    by_keywords = [index.pages[i]["page"] for i in order]

    # Merge: a page ranked high in both lists wins (reciprocal rank fusion)
    combined: dict[int, float] = {}
    for ranking in (by_meaning, by_keywords):
        for rank, page_no in enumerate(ranking):
            combined[page_no] = combined.get(page_no, 0) + 1 / (60 + rank)

    best = sorted(combined, key=combined.get, reverse=True)[:k]
    by_number = {p["page"]: p for p in index.pages}
    return [by_number[page_no] for page_no in best]