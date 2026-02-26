/**
 * Client for the Book RAG API (POST /api/chat).
 *
 * Sends the user question and optional API key to the FastAPI backend. The backend
 * retrieves chunks from ChromaDB and calls OpenAI; response includes answer and sources.
 */
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, catchError, of } from 'rxjs';

/** Backend base URL. CORS is configured for localhost:4200. */
const RAG_BASE = 'http://localhost:8000';

/** Request body for POST /api/chat. */
export interface ChatRequest {
  question: string;
  apiKey?: string;
}

/** Response: answer, source citations, and optional observability fields (timing, prompt preview). */
export interface ChatResponse {
  answer: string;
  sources: Array<{ subsection?: string; page?: number }>;
  retrieval_ms?: number | null;
  openai_ms?: number | null;
  total_ms?: number | null;
  prompt_preview?: string | null;
}

@Injectable({ providedIn: 'root' })
export class RagService {
  constructor(private http: HttpClient) {}

  /**
   * Send a question to the Book RAG endpoint. Returns answer and sources (subsection, page).
   * Use when "Book (ChromaDB)" is enabled in Settings. API key can be passed or set in backend env.
   */
  sendMessage(question: string, apiKey?: string): Observable<ChatResponse> {
    const body: ChatRequest = { question: question.trim(), apiKey: apiKey || undefined };
    return this.http.post<ChatResponse>(`${RAG_BASE}/api/chat`, body).pipe(
      catchError(err => {
        const detail = err?.error?.detail ?? err?.message ?? 'Book RAG failed.';
        return of({ answer: `Error: ${detail}`, sources: [] });
      })
    );
  }
}
