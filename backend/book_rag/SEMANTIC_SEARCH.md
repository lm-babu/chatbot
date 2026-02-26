# How ChromaDB Returns Data and Does Semantic Search

## 1. How data is returned

When you call the chat API with a **question**:

1. **retrieval.retrieve(question)** runs.
2. It gets the Chroma **collection** (your indexed PDF chunks + their embeddings).
3. It calls **collection.query(query_texts=[question], n_results=5, include=["documents", "metadatas"])**.
4. Chroma:
   - Converts `question` into a **vector** (embedding) using the same OpenAI embedding function used at ingest.
   - Finds the **top 5** stored vectors that are closest to this query vector (similarity search).
   - Returns the **documents** (chunk text) and **metadatas** (section, subsection, clause, page) for those 5 chunks.
5. **retrieve()** returns a list of dicts: `[{"text": "...", "metadata": {"section", "subsection", "page", ...}}, ...]`.
6. That list is passed to the prompt builder and then to the LLM, which writes the answer and cites those chunks (sources).

So “return data” = **the top‑k most similar chunk texts + their metadata**, in order of similarity.

---

## 2. How similarity / semantic search works

### Embeddings (vectors)

- Each **chunk of text** is turned into a **vector** (list of numbers) by OpenAI’s **text-embedding-3-small** model.
- The **same model** is used for:
  - **Ingestion:** every chunk from the PDF is embedded and stored in Chroma with its text and metadata.
  - **Query:** the user’s question is embedded into a vector.
- Vectors that are “close” in this space correspond to text that is **semantically similar** (similar meaning), not just similar words. So it’s **semantic search**, not keyword search.

### Similarity in Chroma

- Chroma stores each chunk as:
  - **id**
  - **embedding** (vector from OpenAI)
  - **document** (original text)
  - **metadata** (section, subsection, clause, page)
- On **query**:
  1. The question is embedded with the same OpenAI embedding function → query vector.
  2. Chroma uses an **HNSW** (approximate nearest neighbor) index to find the stored vectors **closest** to the query vector (e.g. by cosine similarity or L2 distance, depending on config).
  3. It returns the **documents** and **metadatas** for those closest vectors.

So:

- **Similarity** = distance between vectors (e.g. cosine similarity: higher = more similar).
- **Semantic search** = “find chunks whose *meaning* is closest to the question,” using those embeddings and the index.

### In your code

- **Embedding function** is set in `chroma_setup.py`: `OpenAIEmbeddingFunction` with `text-embedding-3-small`.
- **Ingestion** (`ingestion.py`): each chunk is added with `collection.add(ids, documents, metadatas)`; Chroma calls the embedding function to get vectors and stores them.
- **Query** (`retrieval.py`): `collection.query(query_texts=[question], n_results=k)`; Chroma embeds the question, runs similarity search, and returns the top‑k **documents** and **metadatas**. That’s how it “returns data” and how “similarity/semantic search” is done.

---

## 3. Where to check that Chroma uses HNSW / ANN

### In this project

Run the Chroma check script; it prints the collection’s index/similarity config (including HNSW-related metadata if present):

```bash
cd backend
.venv\Scripts\activate
python -m book_rag.check_chroma -n 0
```

You’ll see the collection name, document count, and any `hnsw:*` or `space` settings (e.g. `hnsw:space: l2` or `cosine`).

In Python you can also inspect the collection:

```python
from book_rag.chroma_setup import get_client, COLLECTION_NAME
coll = get_client().get_collection(name=COLLECTION_NAME)
print(coll.metadata)   # e.g. hnsw:space, hnsw:M, hnsw:construction_ef, etc.
```

### In ChromaDB’s own code (your venv)

- **Distance functions (used by HNSW):**  
  `backend/.venv/Lib/site-packages/chromadb/utils/distance_functions.py`  
  Comment at top: *“These functions match what the spec of hnswlib is.”* Defines `l2`, `cosine`, `ip` (inner product).

- **HNSW index implementation:**  
  Chroma uses the **chroma-hnswlib** package (dependency of chromadb). In your venv:  
  `backend/.venv/Lib/site-packages/chroma_hnswlib/` or under `chromadb/` (segment/index code that uses hnswlib).

- **Collection metadata / HNSW config:**  
  Tests and config use keys like `hnsw:space`, `hnsw:construction_ef`, `hnsw:M`, `hnsw:search_ef`. Search for `"hnsw"` under `backend/.venv/Lib/site-packages/chromadb/` to see where they’re read and passed to the index.

### In ChromaDB’s GitHub

- **Chroma:** [github.com/chroma-core/chroma](https://github.com/chroma-core/chroma) — search for “hnsw”, “HnswIndexConfig”, or “chroma-hnswlib”.
- **Chroma’s hnswlib fork:** [github.com/chroma-core/hnswlib](https://github.com/chroma-core/hnswlib) — the actual HNSW/ANN implementation used by Chroma.
- **Distance / space:** Collection metadata can set `hnsw:space` to `l2`, `cosine`, or `ip` (see Chroma docs or cookbook for “Collections” / “HNSW”).
