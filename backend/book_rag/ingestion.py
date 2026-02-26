"""
Ingest book PDF: parse into chunks (with metadata) and store in ChromaDB with OpenAI embeddings.

Run once after placing book.pdf in backend/documents/, or whenever the PDF changes.
Usage from backend dir: python -m book_rag.ingestion  (or --openai-api-key sk-... / --pdf path)
"""
import argparse
import os
import sys
from pathlib import Path

from .config import BOOK_PDF_PATH, OPENAI_API_KEY
from .chroma_setup import get_collection, delete_collection
from .pdf_parser import parse_hierarchical, parse_simple_fallback, parse_fixed_size_fallback


def run_ingestion(pdf_path: Path = None, api_key: str = None):
    """
    Load the PDF, parse it into chunks (section/subsection/page metadata), and index in ChromaDB.

    Uses OpenAI for embeddings. Replaces any existing collection. Returns the number of chunks indexed.
    """
    path = pdf_path or BOOK_PDF_PATH
    key = api_key or OPENAI_API_KEY
    if not path.exists():
        raise FileNotFoundError(
            f"Book PDF not found at {path}. "
            "Place the PDF at backend/documents/book.pdf"
        )
    if not key:
        raise ValueError(
            "OpenAI API key required. Pass --openai-api-key sk-... or set OPENAI_API_KEY."
        )

    # Try hierarchical parsing first; fall back to simpler splits if too few chunks
    chunks = parse_hierarchical(path)
    if len(chunks) < 5:
        chunks = parse_simple_fallback(path)
    if len(chunks) < 5:
        chunks = parse_fixed_size_fallback(path)

    if not chunks:
        raise ValueError(
            "No chunks extracted from PDF. The file may be image-only (scanned) with no extractable text, "
            "or the path may be wrong. Try opening the PDF and confirming it has selectable text."
        )

    documents = [c.text for c in chunks]
    metadatas = []
    for c in chunks:
        meta = {k: (v if isinstance(v, (str, int, float, bool)) else str(v)) for k, v in c.metadata.items()}
        metadatas.append(meta)
    ids = [f"chunk_{i}" for i in range(len(documents))]

    # Replace existing index with a fresh one
    delete_collection()
    collection = get_collection(api_key=key)

    # Add in batches (each batch triggers OpenAI embedding calls)
    batch_size = 50
    for i in range(0, len(documents), batch_size):
        batch_ids = ids[i : i + batch_size]
        batch_docs = documents[i : i + batch_size]
        batch_meta = metadatas[i : i + batch_size]
        collection.add(ids=batch_ids, documents=batch_docs, metadatas=batch_meta)

    return len(chunks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest book PDF into ChromaDB.")
    parser.add_argument(
        "--openai-api-key", "-k",
        default=os.environ.get("OPENAI_API_KEY", ""),
        help="OpenAI API key (or set OPENAI_API_KEY)",
    )
    parser.add_argument(
        "--pdf",
        default=None,
        help="Path to PDF (default: backend/documents/book.pdf)",
    )
    args = parser.parse_args()
    pdf_path = Path(args.pdf) if args.pdf else None
    try:
        n = run_ingestion(pdf_path=pdf_path, api_key=args.openai_api_key or None)
        print(f"Ingestion complete: {n} chunks indexed.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
