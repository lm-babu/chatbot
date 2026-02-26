"""
OpenAI client for RAG: build messages from retrieved context, call gpt-4o-mini, return answer + sources.

Uses prompt_builder for the system prompt (answer only from context) and user message
(context + question). Extracts unique (subsection, page) from retrieved chunks for citations.
"""
import logging
import time
from openai import OpenAI
from typing import List, Dict, Any

from .config import CHAT_MODEL, OPENAI_API_KEY
from .prompt_builder import build_messages, format_context

logger = logging.getLogger("cba.rag")
# How much of the context string to include in logs/preview (rest is truncated)
PROMPT_PREVIEW_LEN = 400


def _prompt_preview(context: str, question: str, max_context: int = PROMPT_PREVIEW_LEN) -> str:
    """Build a short preview of the prompt for logging (context may be truncated)."""
    if len(context) <= max_context:
        return f"Context: {context}\nQuestion: {question}"
    return f"Context: {context[:max_context]}... [{len(context)} chars total]\nQuestion: {question}"


def chat_with_sources(
    question: str,
    retrieved: List[Dict[str, Any]],
    api_key: str = None,
) -> dict:
    """
    Format retrieved chunks as context, send to OpenAI, and return answer plus source list.

    Returns dict: answer (str), sources ([{subsection, page}]), openai_sec (float), prompt_preview (str).
    """
    key = api_key or OPENAI_API_KEY
    if not key:
        raise ValueError("OpenAI API key required (env OPENAI_API_KEY or pass api_key).")

    context = format_context(retrieved)
    messages = build_messages(context, question)
    prompt_preview = _prompt_preview(context, question)
    logger.info("OpenAI prompt preview: %s", prompt_preview[:500])

    client = OpenAI(api_key=key)
    t0 = time.perf_counter()
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        temperature=0,
    )
    openai_sec = time.perf_counter() - t0
    logger.info("OpenAI response received in %.3fs", openai_sec)

    answer = (response.choices[0].message.content or "").strip()

    # Deduplicate by (subsection, page) for clean source citations
    seen = set()
    sources = []
    for item in retrieved:
        meta = item.get("metadata", {})
        sub = meta.get("subsection", "")
        page = meta.get("page", "")
        sk = (sub, page)
        if sk not in seen:
            seen.add(sk)
            sources.append({"subsection": sub or "General", "page": page})

    return {
        "answer": answer,
        "sources": sources,
        "openai_sec": openai_sec,
        "prompt_preview": prompt_preview[:1000],
    }
