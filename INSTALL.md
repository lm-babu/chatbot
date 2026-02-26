# CBA ChatAssistant – Installation Guide

Use this guide to install and run the project on a **new machine** (Windows, macOS, or Linux).

---

## 1. Prerequisites

Install the following on the target machine:

| Requirement | Version | Notes |
|-------------|---------|------|
| **Python** | 3.11 or 3.12 | [python.org](https://www.python.org/downloads/). On Windows, use **64-bit** Python. |
| **Node.js** | 18.x or 20.x | [nodejs.org](https://nodejs.org/) (includes npm). |
| **Git** | (optional) | Only if you clone the repo; otherwise copy the project folder. |

**Windows only (for ChromaDB):**  
Building ChromaDB may require **Microsoft Visual C++ 14.0 or greater**. If `pip install chromadb` fails with a C++ error, install [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (Desktop development with C++), or use 64-bit Python so pre-built wheels are used.

---

## 2. Get the project

Either:

- **Copy** the entire `CBAChatBot` folder to the new machine, or  
- **Clone** the repository (if using Git).

Folder structure:

```
CBAChatBot/
├── backend/           # FastAPI + ChromaDB + RAG
├── cba-chat-assistant/ # Angular frontend
└── INSTALL.md         # this file
```

---

## 3. Backend setup

### 3.1 Open a terminal in the project root and go to the backend

**Windows (PowerShell or CMD):**
```powershell
cd path\to\CBAChatBot\backend
```

**macOS / Linux:**
```bash
cd /path/to/CBAChatBot/backend
```

### 3.2 Create and activate a Python virtual environment

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` in the prompt.

### 3.3 Install Python dependencies

```powershell
pip install -r requirements.txt
```

If this fails on Windows with a ChromaDB/hnswlib C++ error, install **Build Tools for Visual Studio** (see Prerequisites) or ensure you are using **64-bit Python**, then run the command again.

### 3.4 Set the OpenAI API key

Create a file named `.env` in the `backend` folder (copy from `.env.example` if it exists):

**Windows (PowerShell):**
```powershell
copy .env.example .env
# Then edit .env and set OPENAI_API_KEY=sk-your-actual-key
```

**macOS / Linux:**
```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY=sk-your-actual-key
```

**.env contents (example):**
```
OPENAI_API_KEY=sk-your-openai-api-key
```

Replace `sk-your-openai-api-key` with your real OpenAI API key.

### 3.5 Place the PDFs

Put your documents in the `backend/documents` folder:

| File | Purpose |
|------|---------|
| `book.pdf` | Book (ChromaDB RAG). Required for “Book” in the app. |

Create the folder if it does not exist:
```powershell
mkdir documents
```
Then copy `book.pdf` into `backend/documents/`.

### 3.6 Build the book index (ChromaDB)

Run ingestion **once** (and again whenever you replace or change `book.pdf`):

```powershell
python -m book_rag.ingestion
```

You should see: `Ingestion complete: NN chunks indexed.`

To pass the API key on the command line instead of using `.env`:
```powershell
python -m book_rag.ingestion -k sk-your-key
```

---

## 4. Frontend setup

### 4.1 Open a **new** terminal and go to the Angular app

**Windows:**
```powershell
cd path\to\CBAChatBot\cba-chat-assistant
```

**macOS / Linux:**
```bash
cd /path/to/CBAChatBot/cba-chat-assistant
```

### 4.2 Install Node dependencies

```powershell
npm install
```

---

## 5. Run the application

You need **two terminals**: one for the backend, one for the frontend.

### Terminal 1 – Backend (FastAPI)

```powershell
cd path\to\CBAChatBot\backend
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Leave this running. You should see something like: `Uvicorn running on http://0.0.0.0:8000`.

### Terminal 2 – Frontend (Angular)

```powershell
cd path\to\CBAChatBot\cba-chat-assistant
npm start
```

The browser should open at **http://localhost:4200**. If not, open that URL manually.

### Using the app

1. Click the **key icon** (Settings).
2. Enter your **OpenAI API key** if not already set.
3. Turn on **Book (ChromaDB)** to use the ChromaDB RAG over `book.pdf`.
4. Start a new chat and ask a question; answers will include **sources** (subsection, page) when using Book RAG.

---

## 6. Optional: Verify ChromaDB data

From the `backend` folder (with venv active):

```powershell
python -m book_rag.check_chroma
```

This prints the number of chunks and a short preview of the first few. Use `-n 20` or `--all` to see more.

---

## 7. Troubleshooting

| Problem | What to do |
|--------|------------|
| **ChromaDB / hnswlib build error on Windows** | Install [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/) (C++), or install **64-bit Python** and run `pip install -r requirements.txt` again. |
| **“No chunks extracted from PDF”** | Ensure `book.pdf` is in `backend/documents/` and has **selectable text** (not a scan-only PDF). Re-run ingestion. |
| **OpenAI API errors** | Check `.env` has a valid `OPENAI_API_KEY` and that the key has credits/permissions. |
| **Frontend can’t reach backend** | Ensure the backend is running on port 8000 and that nothing is blocking it. The Angular app calls `http://localhost:8000` for the API. |
| **Port 8000 or 4200 in use** | Stop the other process using that port, or change the port (e.g. `uvicorn main:app --reload --port 8001` and update the frontend API base URL if needed). |

---

## 8. Summary checklist

- [ ] Python 3.11+ and Node.js 18+ installed  
- [ ] Project copied or cloned to the new machine  
- [ ] Backend: `cd backend` → venv created and activated → `pip install -r requirements.txt`  
- [ ] Backend: `.env` created with `OPENAI_API_KEY=sk-...`  
- [ ] Backend: `book.pdf` in `backend/documents/`  
- [ ] Backend: `python -m book_rag.ingestion` run successfully  
- [ ] Frontend: `cd cba-chat-assistant` → `npm install`  
- [ ] Terminal 1: `uvicorn main:app --reload --host 0.0.0.0 --port 8000`  
- [ ] Terminal 2: `npm start`  
- [ ] Browser: open http://localhost:4200, enable Book (ChromaDB) in Settings, and chat  
