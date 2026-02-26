# CBA ChatAssistant – FastAPI Backend

Backend for the Angular ChatAssistant: **Book** RAG (ChromaDB + OpenAI).

## Book PDF

- Put **`book.pdf`** in `backend/documents/`.
- Run ingestion once: `python -m book_rag.ingestion` (requires `OPENAI_API_KEY` in `.env`).
- The app uses **ChromaDB** (persistent under `chroma_book_db/`) and **OpenAI** (embeddings + gpt-4o-mini).

## Tech stack

- **Python 3.11+**
- **FastAPI** – API server
- **ChromaDB** – vector store for the book
- **OpenAI** – embeddings and chat (gpt-4o-mini)

## Install and run

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

Create `backend/.env` with `OPENAI_API_KEY=sk-...`. Then:

```bash
python -m book_rag.ingestion
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API: **http://localhost:8000**
- Docs: **http://localhost:8000/docs**

## API

- **POST /api/chat** – Book RAG. Body: `{ "question", "apiKey" (optional if set in env) }`. Response: `{ "answer", "sources" }`.
- **GET /health** – `{ "status": "ok" }`.
