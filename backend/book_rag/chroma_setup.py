"""
ChromaDB setup for book RAG: persistent client, OpenAI embedding function, and collection helpers.

The collection stores document chunks with embeddings; ingestion and retrieval both use
the same OpenAI embedding model so queries match the indexed chunks.
"""
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.utils import embedding_functions

from .config import (
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
)


def get_client():
    """Return a persistent Chroma client. Data is stored under CHROMA_PERSIST_DIR."""
    CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_PERSIST_DIR))


def get_openai_embedding_function(api_key: Optional[str] = None):
    """Return a Chroma-compatible embedding function that calls OpenAI (text-embedding-3-small)."""
    key = api_key or OPENAI_API_KEY
    kwargs = {"model_name": EMBEDDING_MODEL}
    if key:
        kwargs["api_key"] = key
    else:
        kwargs["api_key_env_var"] = "OPENAI_API_KEY"
    return embedding_functions.OpenAIEmbeddingFunction(**kwargs)


def get_collection(api_key: Optional[str] = None):
    """Get or create the book collection. Uses OpenAI for embeddings on add/query."""
    client = get_client()
    ef = get_openai_embedding_function(api_key)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"description": "Book chunks"},
    )


def collection_exists() -> bool:
    """Return True if the collection exists and has at least one document (index is ready)."""
    try:
        client = get_client()
        coll = client.get_collection(name=COLLECTION_NAME)
        return coll.count() > 0
    except Exception:
        return False


def delete_collection():
    """Delete the collection. Used by ingestion before re-indexing so the new run replaces the old index."""
    client = get_client()
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
