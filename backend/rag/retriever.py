"""Retrieval helper used by every specialized agent."""
from typing import List, Dict
from backend.vectorstore.chroma_store import vector_store


def retrieve_context(query: str, k: int = 4, source_filter: str = None) -> List[Dict]:
    """Return top-k relevant chunks (with metadata) for a query, optionally
    restricted to a specific knowledge-base source file (e.g. RefundPolicy.pdf)."""
    where = {"source": source_filter} if source_filter else None
    return vector_store.similarity_search(query, k=k, where=where)


def _dedupe_chunks(chunks: List[Dict]) -> List[Dict]:
    """Chunking uses overlapping windows, so adjacent/duplicate chunks often
    share large spans of text. Drop any chunk that's a substring of one
    already kept (or vice versa) to avoid repeating the same sentences."""
    kept = []
    kept_texts = []
    for c in chunks:
        text = " ".join(c["content"].split())
        if any(text in existing or existing in text for existing in kept_texts):
            continue
        kept_texts.append(text)
        kept.append(c)
    return kept


def format_context(chunks: List[Dict]) -> str:
    deduped = _dedupe_chunks(chunks)
    return "\n\n".join(f"[{c['metadata'].get('source')}] {c['content']}" for c in deduped)