# Where to see HNSW / ANN in the code

Your app calls ChromaDB; ChromaDB uses **hnswlib** for vector search. Here is the call chain and the exact files/lines.

---

## 1. Your project (entry point)

You trigger the search here:

**`backend/book_rag/retrieval.py`** — around lines 28–32:

```python
results = collection.query(
    query_texts=[question],
    n_results=min(k, collection.count()),
    include=["documents", "metadatas"],
)
```

`collection` is a ChromaDB collection. Its `.query()` eventually uses the HNSW index inside ChromaDB.

---

## 2. ChromaDB (inside your venv)

ChromaDB implements the vector index and search with **hnswlib**. These are under your virtualenv.

### HNSW index and search (the actual ANN)

**File:** `backend/.venv/Lib/site-packages/chromadb/segment/impl/vector/local_hnsw.py`

- **Line 26:** `import hnswlib` — Chroma imports the HNSW library.
- **Line 36:** `class LocalHnswSegment(VectorReader)` — segment that holds the index.
- **Line 43:** `_index: Optional[hnswlib.Index]` — the hnswlib index object.
- **Lines 161–165:** **Search (ANN):** `result_labels, distances = self._index.knn_query(...)` — this is the approximate nearest neighbor query.
- **Lines 206–216:** **Index creation:** `index = hnswlib.Index(space=self._params.space, dim=dimensionality)` and `index.init_index(...)` — creates the HNSW index (space can be `l2`, `cosine`, or `ip`).
- **Lines 277–279:** **Add vectors:** `index.add_items(vectors_to_write, labels_to_write)` — vectors are added to the HNSW graph.

So the place where “search” becomes HNSW/ANN is **`local_hnsw.py`**, around **lines 161–165** (`knn_query`).

### HNSW parameters (space, M, ef, etc.)

**File:** `backend/.venv/Lib/site-packages/chromadb/segment/impl/vector/hnsw_params.py`

- **Lines 10–16:** Parameters like `hnsw:space` (l2/cosine/ip), `hnsw:construction_ef`, `hnsw:search_ef`, `hnsw:M`, etc.
- **Lines 55–58:** Defaults: `space="l2"`, `construction_ef=100`, `search_ef=100`, `M=16`.

### Distance functions (used by hnswlib)

**File:** `backend/.venv/Lib/site-packages/chromadb/utils/distance_functions.py`

- **Line 2:** Comment: *“These functions match what the spec of hnswlib is.”*
- **Lines 11–33:** `l2`, `cosine`, and `ip` (inner product) — the same distance/similarity options as in HNSW.

### Persistent HNSW (on-disk index)

**File:** `backend/.venv/Lib/site-packages/chromadb/segment/impl/vector/local_persistent_hnsw.py`

Same idea as `local_hnsw.py` but for a persistent (on-disk) HNSW index.

---

## 3. Summary

| What you want to see | Where |
|----------------------|--------|
| Your code that triggers search | `backend/book_rag/retrieval.py` — `collection.query(...)` |
| HNSW index creation and **knn_query** (ANN) | `backend/.venv/.../chromadb/segment/impl/vector/local_hnsw.py` — lines 26, 43, 161–165, 206–216, 277–279 |
| HNSW parameters (space, M, ef) | `backend/.venv/.../chromadb/segment/impl/vector/hnsw_params.py` |
| Distance functions (l2, cosine, ip) | `backend/.venv/.../chromadb/utils/distance_functions.py` |

Path note: Replace `backend/.venv` with your full path (e.g. `c:\Users\...\CBAChatBot\backend\.venv` on Windows). Same for `Lib\site-packages` (Windows) or `lib/python3.x/site-packages` (Linux/macOS).
