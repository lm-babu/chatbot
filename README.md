# CBA ChatAssistant

Chat UI (Angular) + FastAPI backend with **Book** RAG (ChromaDB + OpenAI). Put your PDF in `backend/documents/book.pdf`; answers include sources (subsection, page).

---

## Setup on another machine

Use these steps to install and run the project on a new computer.

### Prerequisites

- **Python** 3.11 or 3.12 ([python.org](https://www.python.org/downloads/)) — on Windows use **64-bit**
- **Node.js** 18+ ([nodejs.org](https://nodejs.org/))
- **Windows:** If `pip install chromadb` fails with a C++ error, install [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) or use 64-bit Python

### 1. Get the project

- **To put this project on GitHub:** see **[GITHUB_SETUP.md](GITHUB_SETUP.md)** (create repo, push, optional .env/PDF notes).
- **To run it elsewhere:** copy the folder or clone the repo, then follow steps 2–4 below.

### 2. Backend

```powershell
cd CBAChatBot\backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

Create `backend\.env` with your OpenAI key:

```
OPENAI_API_KEY=sk-your-openai-api-key
```

Put **book.pdf** in `backend\documents\`. Then build the ChromaDB index (run once):

```powershell
python -m book_rag.ingestion
```

### 3. Frontend

In a new terminal:

```powershell
cd CBAChatBot\cba-chat-assistant
npm install
```

### 4. Run

**Terminal 1 – backend:**

```powershell
cd CBAChatBot\backend
.venv\Scripts\activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 – frontend:**

```powershell
cd CBAChatBot\cba-chat-assistant
npm start
```

Open **http://localhost:4200**. In Settings (key icon), turn on **Book (ChromaDB)** and add your OpenAI key if needed. Then chat; answers will cite sources from the PDF.

---

## Project structure

| Path | Description |
|------|-------------|
| `backend/` | FastAPI app, ChromaDB, Book RAG |
| `backend/documents/` | Put `book.pdf` here |
| `backend/book_rag/` | Book RAG: ingestion, ChromaDB, retrieval, pipeline |
| `cba-chat-assistant/` | Angular 19 app (chat UI, settings, theme) |

---

## Optional commands

| Command | Description |
|--------|-------------|
| `python -m book_rag.ingestion -k sk-...` | Ingest PDF with API key on command line |
| `python -m book_rag.check_chroma` | View ChromaDB chunk count and sample data |
| `python -m book_rag.check_chroma -n 20` | Show first 20 chunks |

---

## More detail

For troubleshooting, Windows C++ notes, and a full checklist, see **[INSTALL.md](INSTALL.md)**.
