"""
ChromaDB-backed vector store for the RAG pipeline.

Stores document chunks + metadata (source filename, chunk id) and supports
similarity search using the embeddings produced by `backend.embeddings.embedder`.
"""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings

from backend.config import settings
from backend.embeddings.embedder import embed_texts, embed_query


class ChromaVectorStore:
    def __init__(self, persist_directory: str = None, collection_name: str = None):
        self.persist_directory = persist_directory or settings.CHROMA_PERSIST_DIR
        self.collection_name = collection_name or settings.CHROMA_COLLECTION_NAME
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name, metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, chunks: List[str], metadatas: List[Dict], ids: List[str]):
        embeddings = embed_texts(chunks)
        self.collection.upsert(
            documents=chunks, embeddings=embeddings, metadatas=metadatas, ids=ids
        )

    def similarity_search(self, query: str, k: int = 4, where: Optional[Dict] = None):
        query_embedding = embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding], n_results=k, where=where
        )
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        return [
            {"content": d, "metadata": m, "score": 1 - dist}
            for d, m, dist in zip(docs, metas, distances)
        ]

    def count(self) -> int:
        return self.collection.count()


# Singleton instance used across the app
vector_store = ChromaVectorStore()
