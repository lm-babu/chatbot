/**
 * Chat panel: displays messages and sends user input to either Book RAG (backend) or OpenAI chat.
 *
 * When "Book (ChromaDB)" is on in Settings, each message goes to POST /api/chat (RAG).
 * Otherwise, the conversation is sent to OpenAI via LlmService (no RAG). Messages and
 * loading state come from ChatService; API key and Book RAG toggle from ApiSettingsService.
 */
import { Component, inject, ViewChild, ElementRef, AfterViewChecked, signal } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';
import { ChatService } from '../core/chat.service';
import { LlmService } from '../core/llm.service';
import { RagService } from '../core/rag.service';
import { ApiSettingsService } from '../shared/api-settings.service';
import { MessageComponent } from './message/message.component';
import { TypingIndicatorComponent } from './typing-indicator/typing-indicator.component';
import { ChatInputComponent } from './input/input.component';

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [MatIconModule, MessageComponent, TypingIndicatorComponent, ChatInputComponent],
  templateUrl: './chat.component.html',
  styleUrl: './chat.component.scss'
})
export class ChatComponent implements AfterViewChecked {
  private chat = inject(ChatService);
  private llm = inject(LlmService);
  private rag = inject(RagService);
  private apiSettings = inject(ApiSettingsService);
  private shouldScroll = false;

  @ViewChild('messagesEnd') messagesEndRef!: ElementRef<HTMLDivElement>;

  /** True while waiting for RAG or OpenAI response. */
  readonly loading = signal(false);

  get messages() {
    return this.chat.messages();
  }

  /** Scroll to bottom after new messages are rendered. */
  ngAfterViewChecked(): void {
    if (this.shouldScroll) {
      this.scrollToBottom();
      this.shouldScroll = false;
    }
  }

  /**
   * Handle send: add user message, then call Book RAG or OpenAI depending on Settings.
   * Appends answer (and sources for RAG) to the chat and clears loading.
   */
  onSend(text: string): void {
    this.chat.addUserMessage(text);
    this.shouldScroll = true;
    this.loading.set(true);

    const apiKey = this.apiSettings.apiKey();

    if (this.apiSettings.bookRagEnabled()) {
      this.rag.sendMessage(text.trim(), apiKey).subscribe({
        next: res => {
          const msg = res.sources?.length ? `${res.answer}\n\nSources: ${res.sources.map(s => `${s.subsection ?? ''} p.${s.page ?? ''}`).join(', ')}` : res.answer;
          this.chat.addAssistantMessage(msg || 'No response.');
          this.shouldScroll = true;
          this.loading.set(false);
        },
        error: () => {
          this.chat.addAssistantMessage('Error: Book RAG failed. Is the backend running and index built (python -m book_rag.ingestion)?');
          this.shouldScroll = true;
          this.loading.set(false);
        }
      });
    } else {
      const session = this.chat.activeSession();
      const messages = (session?.messages ?? []).map(m => ({ role: m.role, content: m.content }));
      this.llm.generate(messages).subscribe({
        next: res => {
          this.chat.addAssistantMessage(res.text || 'No response.');
          this.shouldScroll = true;
          this.loading.set(false);
        },
        error: () => {
          this.chat.addAssistantMessage(
            'Error: Could not get a response. Use Settings (key icon) to set your OpenAI API key.'
          );
          this.shouldScroll = true;
          this.loading.set(false);
        }
      });
    }
  }

  /** Scroll the messages area to the bottom (smooth). */
  private scrollToBottom(): void {
    const el = this.messagesEndRef?.nativeElement;
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'end' });
    }
  }
}
