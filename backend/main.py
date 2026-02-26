"""
FastAPI backend for Angular ChatAssistant: Book RAG (ChromaDB + OpenAI).

Exposes:
  - POST /api/chat  → Book RAG: question → ChromaDB retrieval → OpenAI → answer + sources
  - GET  /health    → Health check

Requires OPENAI_API_KEY (env or request body). Run `python -m book_rag.ingestion` once to index the PDF.
"""
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from book_rag.pipeline import chat as book_chat

# --- Logging: observability for RAG timing and requests ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("cba.api")


# --- Request/Response models for /api/chat ---

class ChatRequest(BaseModel):
    """Incoming chat request: user question and optional API key (else from env)."""
    model_config = ConfigDict(populate_by_name=True)
    question: str = Field(..., min_length=1)
    api_key: str | None = Field(None, alias="apiKey")


class ChatResponse(BaseModel):
    """Response: answer text, source citations, and optional timing/prompt preview for observability."""
    answer: str
    sources: list[dict]  # [ {"subsection": str, "page": int}, ... ]
    retrieval_ms: float | None = None
    openai_ms: float | None = None
    total_ms: float | None = None
    prompt_preview: str | None = None


# --- FastAPI app and CORS (allow Angular dev server) ---

app = FastAPI(
    title="CBA ChatAssistant API",
    description="Book RAG: ChromaDB + OpenAI (gpt-4o-mini).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(body: ChatRequest):
    """
    Book RAG endpoint: runs retrieval (ChromaDB) then LLM (OpenAI gpt-4o-mini).
    Returns answer, sources (subsection, page), and optional timing/prompt preview.
    """
    # Resolve API key from body or environment
    api_key = (body.api_key or "").strip() or None
    if not api_key:
        import os
        api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="OpenAI API key required. Set OPENAI_API_KEY env or send apiKey in request body.",
        )
    try:
        result = book_chat(question=body.question, api_key=api_key)
        # Convert seconds to milliseconds for response
        retrieval_ms = (result.get("retrieval_sec") * 1000) if result.get("retrieval_sec") is not None else None
        openai_ms = (result.get("openai_sec") * 1000) if result.get("openai_sec") is not None else None
        total_ms = (result.get("total_sec") * 1000) if result.get("total_sec") is not None else None
        logger.info(
            "chat request | question=%s | retrieval_ms=%s | openai_ms=%s | total_ms=%s",
            body.question[:60], retrieval_ms, openai_ms, total_ms,
        )
        return ChatResponse(
            answer=result["answer"],
            sources=result.get("sources", []),
            retrieval_ms=round(retrieval_ms, 1) if retrieval_ms is not None else None,
            openai_ms=round(openai_ms, 1) if openai_ms is not None else None,
            total_ms=round(total_ms, 1) if total_ms is not None else None,
            prompt_preview=result.get("prompt_preview"),
        )
    except Exception as e:
        logger.exception("chat failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    """Simple health check for load balancers or monitoring."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
