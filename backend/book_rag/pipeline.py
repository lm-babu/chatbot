"""
End-to-end RAG pipeline: question → ChromaDB retrieval → build prompt → OpenAI → answer + sources.

Entry point: chat(question, api_key). Handles greetings (no LLM), missing index, and full RAG flow.
Returns dict with answer, sources, and optional timing/prompt_preview for observability.
"""
import logging
import time
from typing import Dict, Any

from .retrieval import retrieve
from .openai_client import chat_with_sources
from .chroma_setup import collection_exists

logger = logging.getLogger("cba.rag")

# --- Greetings: short replies without hitting ChromaDB or OpenAI ---
GREETINGS = {
    "hi", "hello", "hey", "howdy", "hi there", "hello there", "greetings", "yo",
    "good morning", "good afternoon", "good evening",
}
GREETING_RESPONSE = (
    "Hello! How can I help you with the book today? "
    "Ask about any topic covered in the document."
)


def _is_greeting(text: str) -> bool:
    """Returns True if the message is a short greeting (e.g. hi, hello) to skip RAG/LLM."""
    t = (text or "").strip().lower().rstrip(".!?")
    return t in GREETINGS


def chat(question: str, api_key: str = None) -> Dict[str, Any]:
    """
    Run the full RAG flow: retrieve top-k chunks from ChromaDB, then call OpenAI with context.

    Returns dict with: answer, sources (subsection, page), retrieval_sec, openai_sec, total_sec,
    prompt_preview. Greetings and error cases return early with no retrieval/OpenAI.
    """
    total_start = time.perf_counter()
    out = {"answer": "", "sources": [], "retrieval_sec": None, "openai_sec": None, "total_sec": None, "prompt_preview": None}

    # Short-circuit: greetings get a fixed reply
    if _is_greeting(question):
        out["answer"] = GREETING_RESPONSE
        out["total_sec"] = time.perf_counter() - total_start
        return out

    # Ensure the book index exists (user must run ingestion first)
    if not collection_exists():
        out["answer"] = (
            "The book index is not built yet. Run the ingestion script first: "
            "python -m book_rag.ingestion (and set OPENAI_API_KEY). Place the PDF at backend/documents/book.pdf."
        )
        out["total_sec"] = time.perf_counter() - total_start
        return out

    # Step 1: embed question and query ChromaDB for top-k chunks
    retrieved, retrieval_sec = retrieve(question, api_key=api_key)
    out["retrieval_sec"] = retrieval_sec
    logger.info("RAG retrieval took %.3fs for question: %s", retrieval_sec, question[:100])

    # No relevant chunks found
    if not retrieved:
        out["answer"] = "This is not specified in the document."
        out["total_sec"] = time.perf_counter() - total_start
        return out

    # Step 2: build prompt from chunks and call OpenAI
    result = chat_with_sources(question, retrieved, api_key=api_key)
    out["answer"] = result["answer"]
    out["sources"] = result["sources"]
    out["openai_sec"] = result.get("openai_sec")
    out["prompt_preview"] = result.get("prompt_preview")
    out["total_sec"] = time.perf_counter() - total_start

    logger.info(
        "RAG observability | question=%s | retrieval_sec=%.3f | openai_sec=%.3f | total_sec=%.3f",
        question[:80], retrieval_sec, out["openai_sec"] or 0, out["total_sec"],
    )
    return out
