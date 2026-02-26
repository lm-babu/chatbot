"""
Configuration for Book RAG (ChromaDB + OpenAI).

Central place for paths, model names, and retrieval settings.
Loads OPENAI_API_KEY from backend/.env if dotenv is available.
"""
import os
from pathlib import Path

# --- Paths ---
BACKEND_DIR = Path(__file__).resolve().parent.parent
try:
    from dotenv import load_dotenv
    load_dotenv(BACKEND_DIR / ".env")
except ImportError:
    pass

DOCUMENTS_DIR = BACKEND_DIR / "documents"
BOOK_PDF_PATH = DOCUMENTS_DIR / "book.pdf"

# --- ChromaDB: where the vector index is stored and collection name ---
CHROMA_PERSIST_DIR = BACKEND_DIR / "chroma_book_db"
COLLECTION_NAME = "book"

# --- OpenAI: used for embeddings (ingestion + retrieval) and chat (gpt-4o-mini) ---
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"

# --- Retrieval: how many chunks to fetch from ChromaDB per question ---
TOP_K = 5

# --- ChromaDB HNSW: distance metric; change only before re-running ingestion ---
CHROMA_DISTANCE_METRIC = "cosine"  # "l2" | "cosine" | "ip" (inner product)
# Optional HNSW tuning (Chroma defaults if not set):
# CHROMA_HNSW_CONSTRUCTION_EF = 100   # build-time search width
# CHROMA_HNSW_SEARCH_EF = 100         # query-time search width
# CHROMA_HNSW_M = 16                  # max neighbors per node
