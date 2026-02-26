/**
 * Calls OpenAI chat completions API (proxied via angular.json / proxy.conf).
 *
 * Used when "Book (ChromaDB)" is off: the full conversation is sent to OpenAI
 * for a plain chat response. Requires API key from ApiSettingsService.
 */
import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, map, catchError, of } from 'rxjs';
import { ApiSettingsService } from '../shared/api-settings.service';

export interface OpenAIChatMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
}
export interface OpenAIChatRequest {
  model: string;
  messages: OpenAIChatMessage[];
}
export interface OpenAIChatResponse {
  choices?: Array<{ message?: { content?: string } }>;
}

@Injectable({ providedIn: 'root' })
export class LlmService {
  private readonly openaiModel = 'gpt-3.5-turbo';

  constructor(
    private http: HttpClient,
    private apiSettings: ApiSettingsService
  ) {}

  /**
   * Send the conversation to OpenAI and return the assistant reply text.
   * If no API key is set, returns an error message observable.
   */
  generate(messages: Array<{ role: string; content: string }>): Observable<{ text: string }> {
    const apiKey = this.apiSettings.apiKey().trim();
    if (!apiKey) {
      return of({
        text: 'Error: OpenAI API key required. Open Settings (key icon) and add your API key.'
      });
    }
    return this.generateOpenAI(messages, apiKey);
  }

  private generateOpenAI(
    messages: Array<{ role: string; content: string }>,
    apiKey: string
  ): Observable<{ text: string }> {
    const body: OpenAIChatRequest = {
      model: this.openaiModel,
      messages: messages.map(m => ({
        role: (m.role === 'user' ? 'user' : m.role === 'assistant' ? 'assistant' : 'user') as 'user' | 'assistant' | 'system',
        content: m.content
      }))
    };
    const headers = new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: `Bearer ${apiKey}`
    });
    return this.http
      .post<OpenAIChatResponse>('/api/openai/v1/chat/completions', body, { headers })
      .pipe(
        map(res => ({
          text: res.choices?.[0]?.message?.content?.trim() ?? ''
        })),
        catchError(err => {
          console.error('OpenAI request failed', err);
          const body = err?.error;
          const msg =
            (typeof body === 'object' && body?.error?.message) ||
            (typeof body === 'string' && body) ||
            err?.message ||
            `Request failed (${err?.status ?? 'unknown'}). Check your API key in Settings (key icon) and try again.`;
          return of({ text: `Error: ${msg}` });
        })
      );
  }

  /** Build a plain-text context string from the last N turns (for legacy/compat). */
  buildContext(messages: Array<{ role: string; content: string }>, maxTurns = 5): string {
    const recent = messages.slice(-maxTurns * 2);
    return recent
      .map(m => (m.role === 'user' ? `User: ${m.content}` : `Assistant: ${m.content}`))
      .join('\n');
  }
}
