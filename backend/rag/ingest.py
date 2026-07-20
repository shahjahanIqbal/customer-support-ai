"""
Module 7 - RAG ingestion pipeline.

Documents -> Split into chunks -> Generate embeddings -> Store embeddings (ChromaDB)

Run directly to (re)build the vector store from every file in knowledge_base/:
    python -m backend.rag.ingest
"""
import os
import glob
from typing import List
from pypdf import PdfReader

from backend.vectorstore.chroma_store import vector_store

KB_DIR = os.getenv("KNOWLEDGE_BASE_DIR", "./knowledge_base")
CHUNK_SIZE = 500       # characters per chunk
CHUNK_OVERLAP = 80


def read_pdf(path: str) -> str:
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    text = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]


def ingest_directory(directory: str = KB_DIR):
    files = glob.glob(os.path.join(directory, "*.pdf")) + glob.glob(os.path.join(directory, "*.txt"))
    total_chunks = 0
    for filepath in files:
        filename = os.path.basename(filepath)
        text = read_pdf(filepath) if filepath.endswith(".pdf") else read_text_file(filepath)
        chunks = chunk_text(text)
        ids = [f"{filename}-{i}" for i in range(len(chunks))]
        metadatas = [{"source": filename, "chunk_index": i} for i in range(len(chunks))]
        if chunks:
            vector_store.add_documents(chunks, metadatas, ids)
            total_chunks += len(chunks)
        print(f"Ingested {filename}: {len(chunks)} chunks")
    print(f"Done. Total chunks stored: {total_chunks}. Vector store now has {vector_store.count()} entries.")


if __name__ == "__main__":
    ingest_directory()
