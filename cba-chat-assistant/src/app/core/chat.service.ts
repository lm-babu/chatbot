import { Injectable, signal, computed } from '@angular/core';
import { Message, ChatSession } from '../shared/models/message.model';

const STORAGE_KEY = 'cba-chat-sessions';

@Injectable({ providedIn: 'root' })
export class ChatService {
  private readonly sessionsSignal = signal<ChatSession[]>(this.loadSessions());
  private readonly activeSessionIdSignal = signal<string | null>(null);

  readonly sessions = this.sessionsSignal.asReadonly();
  readonly activeSessionId = this.activeSessionIdSignal.asReadonly();

  readonly activeSession = computed(() => {
    const id = this.activeSessionIdSignal();
    return this.sessionsSignal().find(s => s.id === id) ?? null;
  });

  readonly messages = computed(() => this.activeSession()?.messages ?? []);
  readonly hasSessions = computed(() => this.sessionsSignal().length > 0);

  startNewChat(): void {
    const session: ChatSession = {
      id: this.generateId(),
      title: 'New Chat',
      messages: [],
      createdAt: new Date()
    };
    this.sessionsSignal.update(list => [session, ...list]);
    this.activeSessionIdSignal.set(session.id);
    this.persist();
  }

  selectSession(id: string): void {
    this.activeSessionIdSignal.set(id);
  }

  addUserMessage(content: string): void {
    const session = this.activeSession();
    if (!session) {
      this.startNewChat();
      this.addUserMessage(content);
      return;
    }
    const msg: Message = {
      id: this.generateId(),
      role: 'user',
      content: content.trim(),
      timestamp: new Date()
    };
    this.updateSession(session.id, s => ({
      ...s,
      title: s.messages.length === 0 ? content.slice(0, 50) || 'New Chat' : s.title,
      messages: [...s.messages, msg]
    }));
    this.persist();
  }

  addAssistantMessage(content: string): void {
    const session = this.activeSession();
    if (!session) return;
    const msg: Message = {
      id: this.generateId(),
      role: 'assistant',
      content,
      timestamp: new Date()
    };
    this.updateSession(session.id, s => ({
      ...s,
      messages: [...s.messages, msg]
    }));
    this.persist();
  }

  clearHistory(): void {
    this.sessionsSignal.set([]);
    this.activeSessionIdSignal.set(null);
    localStorage.removeItem(STORAGE_KEY);
  }

  private updateSession(id: string, fn: (s: ChatSession) => ChatSession): void {
    this.sessionsSignal.update(list =>
      list.map(s => (s.id === id ? fn(s) : s))
    );
  }

  private loadSessions(): ChatSession[] {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw) as Array<{
        id: string;
        title: string;
        messages: Array<{ id: string; role: 'user' | 'assistant'; content: string; timestamp: string }>;
        createdAt: string;
      }>;
      return parsed.map(s => ({
        ...s,
        messages: s.messages.map(m => ({ ...m, timestamp: new Date(m.timestamp) })),
        createdAt: new Date(s.createdAt)
      }));
    } catch {
      return [];
    }
  }

  private persist(): void {
    const list = this.sessionsSignal();
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  }

  private generateId(): string {
    return `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`;
  }
}
