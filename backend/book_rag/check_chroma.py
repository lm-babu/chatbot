"""
CLI to inspect the book ChromaDB index: document count and optional chunk preview.

Run from backend dir:
  python -m book_rag.check_chroma           # first 5 chunks
  python -m book_rag.check_chroma -n 20     # first 20 chunks
  python -m book_rag.check_chroma -n 0      # count only
  python -m book_rag.check_chroma --all     # all chunks
"""
import argparse
import sys
from .chroma_setup import get_client, COLLECTION_NAME


def main():
    """Load the book collection and print count plus optional chunk text/metadata."""
    parser = argparse.ArgumentParser(description="View ChromaDB book data")
    parser.add_argument("-n", "--limit", type=int, default=5, help="Max chunks to show (default 5)")
    parser.add_argument("--all", action="store_true", help="Show all chunks")
    args = parser.parse_args()

    client = get_client()
    try:
        coll = client.get_collection(name=COLLECTION_NAME)
    except Exception as e:
        print(f"Collection '{COLLECTION_NAME}' not found: {e}")
        print("Run ingestion first: python -m book_rag.ingestion")
        sys.exit(1)

    n = coll.count()
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Total documents: {n}")

    # Show index/similarity config (HNSW and distance space)
    meta = getattr(coll, "metadata", None) or {}
    if meta:
        print("Index / similarity config (HNSW):")
        for k, v in sorted(meta.items()):
            if k.startswith("hnsw:") or k in ("space", "description"):
                print(f"  {k}: {v}")
    print()

    limit = None if args.all else (args.limit if args.limit > 0 else 0)
    if n > 0 and limit != 0:
        show = min(limit or n, n)
        data = coll.get(limit=show, include=["documents", "metadatas"])
        print(f"--- Showing {len(data['ids'])} chunk(s) ---\n")
        for i, (doc_id, doc, meta) in enumerate(
            zip(data["ids"], data["documents"], data["metadatas"] or [{}] * len(data["ids"])), 1
        ):
            meta = meta or {}
            print(f"[{i}] id: {doc_id}")
            print(f"    page: {meta.get('page')}  |  section: {meta.get('section')}  |  subsection: {meta.get('subsection')}")
            print(f"    clause: {meta.get('clause', '')[:60]}")
            text = (doc or "").strip()
            preview = text[:400] + "..." if len(text) > 400 else text
            print(f"    text: {preview}")
            print()


if __name__ == "__main__":
    main()
