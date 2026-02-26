# Where the prompt (question) is searched in ChromaDB – code locations

This describes how your **user question** becomes a **query** in ChromaDB and where that happens in code.

---

## 1. Your project – entry point

**File:** `backend/book_rag/retrieval.py`

- **Lines 28–33:** You pass the user’s question as `query_texts`:

```python
results = collection.query(
    query_texts=[question],   # <-- your prompt / user question
    n_results=min(k, collection.count()),
    include=["documents", "metadatas"],
)
```

So the “prompt” is the `question` argument to `retrieve(question, ...)`, and it is searched by passing it as `query_texts=[question]` to `collection.query(...)`.

**Where `retrieve` is called:**  
`backend/book_rag/pipeline.py` — line 23: `retrieved = retrieve(question, api_key=api_key)` (the `question` comes from the chat API).

---

## 2. ChromaDB – how the prompt is embedded and then searched

All paths below are under:  
`backend/.venv/Lib/site-packages/chromadb/`

### Step A: Collection receives `query_texts`

**File:** `api/models/Collection.py`

- **Lines 182–261:** `query(query_texts=..., n_results=..., include=...)`
- **Lines 240–251:** Builds a query request and calls the client:

```python
query_request = self._validate_and_prepare_query_request(
    query_texts=query_texts,  # your question is here
    ...
)
query_results = self._client._query(
    ...
    query_embeddings=query_request["embeddings"],  # after embedding, see Step B
    n_results=...,
    ...
)
```

So the prompt is first passed in as `query_texts`, then (after embedding) as `query_embeddings`.

### Step B: Prompt text → embedding (so it can be searched)

**File:** `api/models/CollectionCommon.py`

- **Lines 334–337:** If the query has no precomputed embeddings, Chroma embeds the query records (your `query_texts`):

```python
if query_records["embeddings"] is None:
    validate_record_set_for_embedding(record_set=query_records)
    request_embeddings = self._embed_record_set(
        record_set=query_records, is_query=True
    )
```

- **Lines 702–727:** `_embed_record_set` picks the right field (e.g. `documents` from `query_texts`) and calls `_embed(..., is_query=True)`.
- **Lines 735–739 and 784–785:** For a query, embedding is done with the collection’s embedding function:

```python
def _embed(self, input: Any, is_query: bool = False) -> Embeddings:
    ...
    if is_query:
        return self._embedding_function.embed_query(input=input)  # your question embedded here
```

So the **prompt (question)** is turned into a **vector** in `CollectionCommon.py` via `_embed_record_set` → `_embed(..., is_query=True)` → `embed_query(input=...)`. That vector is what gets searched.

### Step C: Vector search (ANN) – where the “search” happens

**File:** `segment/impl/vector/local_hnsw.py`

- **Lines 134–165:** `query_vectors` receives the **query embedding(s)** (one per prompt) and runs HNSW nearest-neighbor search:

```python
def query_vectors(self, query: VectorQuery) -> ...:
    ...
    result_labels, distances = self._index.knn_query(
        np.array(query_vectors, dtype=np.float32),  # embedded prompt vector(s)
        k=k,
        filter=...,
    )
```

So the **search** of the prompt (as an embedding) in the vector DB is done here: **`local_hnsw.py`**, **lines 161–165** (`knn_query`).

---

## 3. Summary – “where they search the prompt in ChromaDB”

| Step | What happens | Where in code |
|------|----------------|---------------|
| 1 | You pass the user question as the “prompt” to Chroma | **Your code:** `retrieval.py` lines 28–32 — `collection.query(query_texts=[question], ...)` |
| 2 | Chroma turns the prompt into an embedding | **ChromaDB:** `api/models/CollectionCommon.py` — `_embed_record_set(..., is_query=True)` (lines 336–337) and `_embed(..., is_query=True)` → `embed_query(input=input)` (lines 739, 785) |
| 3 | Chroma runs vector search with that embedding | **ChromaDB:** `segment/impl/vector/local_hnsw.py` lines 161–165 — `self._index.knn_query(query_vectors, k=k, ...)` |

So:

- You **give** the prompt to Chroma in **`retrieval.py`** via `query_texts=[question]`.
- Chroma **embeds** that prompt in **`CollectionCommon.py`** with `embed_query`.
- Chroma **searches** that embedding in **`local_hnsw.py`** with `knn_query`.

Path note: Use your real venv path (e.g. `c:\...\CBAChatBot\backend\.venv\Lib\site-packages\chromadb\` on Windows).
