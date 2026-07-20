"""Base class every specialized agent inherits from."""
from backend.rag.retriever import retrieve_context, format_context
from backend.rag.llm_client import generate_response


class BaseAgent:
    name: str = "BaseAgent"
    knowledge_sources: list = None  # restrict retrieval to specific KB files, or None for all

    def handle(self, query: str) -> dict:
        chunks = []
        for source in (self.knowledge_sources or [None]):
            chunks.extend(retrieve_context(query, k=3, source_filter=source))
        context = format_context(chunks)
        answer = generate_response(self.name, context, query)
        return {
            "agent": self.name,
            "response": answer,
            "sources": sorted({c["metadata"].get("source") for c in chunks}) if chunks else [],
        }
