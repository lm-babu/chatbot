/**
 * Persists and exposes user settings: OpenAI API key and Book RAG toggle.
 *
 * Values are stored in localStorage. Used by the chat component to decide
 * whether to call RAG or plain OpenAI and to pass the API key.
 */
import { Injectable, signal, computed } from '@angular/core';

const STORAGE_KEY_API_KEY = 'cba-llm-api-key';
const STORAGE_KEY_BOOK_RAG = 'cba-book-rag';

@Injectable({ providedIn: 'root' })
export class ApiSettingsService {
  private readonly apiKeySignal = signal<string>(this.loadApiKey());
  private readonly bookRagEnabledSignal = signal<boolean>(this.loadBookRagEnabled());

  readonly apiKey = this.apiKeySignal.asReadonly();
  readonly bookRagEnabled = this.bookRagEnabledSignal.asReadonly();
  readonly hasOpenAIKey = computed(() => !!this.apiKeySignal().trim());

  /** Save API key and persist to localStorage. */
  setApiKey(key: string): void {
    const trimmed = key.trim();
    this.apiKeySignal.set(trimmed);
    localStorage.setItem(STORAGE_KEY_API_KEY, trimmed);
  }

  /** Turn Book (ChromaDB) mode on or off and persist. */
  setBookRagEnabled(enabled: boolean): void {
    this.bookRagEnabledSignal.set(enabled);
    localStorage.setItem(STORAGE_KEY_BOOK_RAG, enabled ? '1' : '0');
  }

  private loadBookRagEnabled(): boolean {
    return localStorage.getItem(STORAGE_KEY_BOOK_RAG) === '1';
  }

  private loadApiKey(): string {
    return localStorage.getItem(STORAGE_KEY_API_KEY) ?? '';
  }
}
