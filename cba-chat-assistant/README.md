# CBA ChatAssistant

ChatGPT-style Angular UI for **CBA ChatAssistant** with **Ollama** (local) or **OpenAI** (API key). Aviation-themed layout with dark/light mode.

## Tech stack

- **Angular** 19 (standalone components)
- **Angular Material** (icons, buttons, dialog)
- **SCSS**
- **TypeScript**
- **LLM**: Ollama (local) or OpenAI (API key)

## Run instructions

### Option A: OpenAI (no local install)

1. Get an API key from [OpenAI](https://platform.openai.com/api-keys).
2. Run the app:
   ```bash
   cd cba-chat-assistant
   npm install
   npm start
   ```
3. Open **http://localhost:4200**, click the **key icon** in the navbar, choose **OpenAI**, paste your API key, and Save.
4. Send a message; responses use **gpt-3.5-turbo** (via dev proxy to OpenAI).

### Option B: Ollama (local open-source)

1. Install [Ollama](https://ollama.com), then:
   ```bash
   ollama serve
   ollama pull llama3.2
   ```
2. Run the app (same as above). In Settings (key icon), choose **Ollama**.
3. Send a message; responses come from your local model.

### Option C: RAG (document Q&A with FastAPI backend)

1. Start the **FastAPI backend** (from the `backend/` folder):
   ```bash
   cd ../backend
   .venv\Scripts\activate
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
2. Start the **Angular app** (`npm start` from `cba-chat-assistant/`).
3. In the app: **Settings (key icon)** → turn on **Use RAG (document Q&A)** → Save.
4. In the **sidebar**, click **Upload PDF (RAG)** and upload a PDF.
5. Ask questions in the chat; answers are generated from the uploaded document (Ollama or OpenAI, depending on your provider setting).

The frontend proxies `/api/backend` to `http://localhost:8000`.

## Build for production

```bash
npm run build
```

For production you need the LLM API at the same origin or CORS-enabled. The dev server proxies `/api/ollama` to `http://localhost:11434`; for production, point `LLM_CONFIG.baseUrl` to your deployed Ollama or API gateway.

## Features

- **Navbar**: Flight icon, title "CBA ChatAssistant", **key icon (Settings)**, theme toggle
- **Settings**: Choose **Ollama** (local) or **OpenAI** (API key). Key is stored in `localStorage`.
- **Sidebar**: New Chat, **Upload PDF (RAG)**, chat history list, Clear history
- **Settings**: **Use RAG** toggle – when on, chat uses the FastAPI backend (document Q&A).
- **Chat area**: User messages (right), assistant messages (left), typing indicator, auto scroll
- **LLM**: Ollama (local) or OpenAI (gpt-3.5-turbo). With RAG on, same provider is used for document-based answers.
- **Themes**: Dark and Light
- **Persistence**: Messages and chat sessions in `localStorage`

## Project structure

```
src/app/
├── core/
│   ├── chat.service.ts
│   ├── llm.service.ts      # Ollama API client
│   └── llm.config.ts       # baseUrl, model name
├── layout/
├── chat/
├── shared/
└── app.component.ts
```

## Changing the model

Edit `src/app/core/llm.config.ts` and set `model` to one you’ve pulled, e.g. `'mistral'`, `'phi'`, or `'llama3.2'`.
