"""
Retrieval: embed the user question with OpenAI, query ChromaDB for top-k similar chunks.

Used by the RAG pipeline to fetch context before calling the LLM. Each chunk has
'text' and 'metadata' (section, subsection, clause, page). Also returns elapsed
time in seconds for observability.
"""
import time
from typing import List, Dict, Any, Tuple

from .config import TOP_K, OPENAI_API_KEY
from .chroma_setup import get_collection


def retrieve(question: str, top_k: int = None, api_key: str = None) -> Tuple[List[Dict[str, Any]], float]:
    """
    Embed the question, search ChromaDB, and return matching chunks with metadata.

    Returns:
        (chunks, retrieval_time_sec). Each chunk is {"text": str, "metadata": {...}}.
        metadata includes section, subsection, clause, page for source citations.
    """
    k = top_k or TOP_K
    key = api_key or OPENAI_API_KEY
    if not key:
        raise ValueError("OpenAI API key required for embeddings (env OPENAI_API_KEY or pass api_key).")

    t0 = time.perf_counter()
    try:
        collection = get_collection(api_key=key)
    except Exception:
        return [], time.perf_counter() - t0

    if collection.count() == 0:
        return [], time.perf_counter() - t0

    # Chroma uses the collection's embedding function to embed [question], then similarity search
    results = collection.query(
        query_texts=[question],
        n_results=min(k, collection.count()),
        include=["documents", "metadatas"],
    )
    out = []
    if results["documents"] and results["documents"][0]:
        docs = results["documents"][0]
        metas = (results.get("metadatas") or [[]])[0]
        for i, doc in enumerate(docs):
            meta = metas[i] if i < len(metas) else {}
            out.append({"text": doc, "metadata": meta or {}})
    elapsed = time.perf_counter() - t0
    return out, elapsed
