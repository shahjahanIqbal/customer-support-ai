"""
Embedding module.

Two modes:
1. LOCAL (default) - loads `sentence-transformers/all-MiniLM-L6-v2` (or the
   BAAI/bge-small-en-v1.5 alternative) directly via the `sentence-transformers`
   package. Fast, free, works offline.
2. HF_API - calls the Hugging Face Inference Providers (via huggingface_hub).
   Useful if you don't want to download model weights locally.

Switch modes with the `USE_HF_API` flag below or the EMBEDDING_BACKEND env var.
"""
import os
from functools import lru_cache
from typing import List

from backend.config import settings

USE_HF_API = os.getenv("EMBEDDING_BACKEND", "local").lower() == "hf_api"


@lru_cache(maxsize=1)
def _load_local_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def _embed_local(texts: List[str]) -> List[List[float]]:
    model = _load_local_model()
    return model.encode(texts, normalize_embeddings=True).tolist()


def _embed_hf_api(texts: List[str]) -> List[List[float]]:
    """Call the Hugging Face Inference Providers (feature-extraction task)."""
    from huggingface_hub import InferenceClient

    client = InferenceClient(provider="hf-inference", api_key=settings.HUGGINGFACE_API_KEY)
    embeddings = []
    for text in texts:
        result = client.feature_extraction(model=settings.EMBEDDING_MODEL, inputs=text)
        # Mean-pool token embeddings if the API returns per-token vectors
        if hasattr(result, 'shape') and len(result.shape) == 2:
            embeddings.append(result.mean(axis=0).tolist())
        elif isinstance(result, list) and isinstance(result[0], list):
            embeddings.append([sum(col) / len(col) for col in zip(*result)])
        else:
            embeddings.append(result if isinstance(result, list) else result.tolist())
    return embeddings


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Return a list of embedding vectors for the given list of texts."""
    if not texts:
        return []
    if USE_HF_API:
        return _embed_hf_api(texts)
    return _embed_local(texts)


def embed_query(text: str) -> List[float]:
    return embed_texts([text])[0]
