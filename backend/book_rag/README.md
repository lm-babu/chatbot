# Book RAG (ChromaDB + OpenAI)

Hierarchical RAG for a book PDF. Uses **ChromaDB** (local, persistent) and **OpenAI** (text-embedding-3-small + gpt-4o-mini). No LangChain.

## Structure

- **config.py** – Paths, Chroma persist dir, OpenAI settings, TOP_K.
- **chroma_setup.py** – Persistent Chroma client, collection, OpenAI embedding function.
- **pdf_parser.py** – PDF parsing with section/subsection/clause detection and metadata.
- **ingestion.py** – Build chunks from PDF, add to Chroma with OpenAI embeddings (run once).
- **retrieval.py** – Query Chroma top-k, return text + metadata.
- **prompt_builder.py** – Strict guardrail prompt (answer only from context).
- **openai_client.py** – Call gpt-4o-mini, return answer + sources.
- **pipeline.py** – End-to-end: question → retrieve → prompt → LLM → answer + sources.

## Run locally

### 1. Install dependencies

```bash
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
```

On Windows, ChromaDB may require **Microsoft Visual C++ 14.0+** to build `chroma-hnswlib`. Install [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) if `pip install` fails, or use 64-bit Python.

### 2. Place the book PDF

Put the PDF in the backend documents folder and name it `book.pdf`:

```
backend/documents/book.pdf
```

To use another path or filename, set `BOOK_PDF_PATH` in `book_rag/config.py`.

### 3. Set OpenAI API key

Put it in `backend/.env` (copy from `.env.example`):

```
OPENAI_API_KEY=sk-your-key
```

Or pass when running ingestion: `python -m book_rag.ingestion -k sk-...`

### 4. Run ingestion (once)

From the **backend** directory:

```bash
python -m book_rag.ingestion
```

This parses the PDF into hierarchical chunks, embeds with OpenAI, and stores them in Chroma under `backend/chroma_book_db/`. Re-run after changing the PDF (it replaces the collection).

### 5. Start the FastAPI server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Call the API

**POST /api/chat**

- Body: `{ "question": "...", "apiKey": "sk-..." }` (or set `OPENAI_API_KEY` and omit `apiKey`.)
- Response: `{ "answer": "...", "sources": [ { "subsection": "...", "page": 13 }, ... ] }`

### 7. Angular UI

In the app, open **Settings (key icon)** and turn on **Book (ChromaDB)**. Enter your OpenAI API key if needed. Chat messages will use **POST /api/chat** and show the answer plus sources.

## Document structure assumed

The parser expects a structure like sections, subsections, and numbered clauses. Metadata stored per chunk: `section`, `subsection`, `clause`, `page`. Adjust regexes in `pdf_parser.py` if your PDF format differs.
