import { Component, output, input, signal, viewChild, ElementRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-chat-input',
  standalone: true,
  imports: [FormsModule, MatIconModule, MatButtonModule],
  templateUrl: './input.component.html',
  styleUrl: './input.component.scss'
})
export class ChatInputComponent {
  sendMessage = output<string>();
  disabled = input<boolean>(false);

  private textareaRef = viewChild<ElementRef<HTMLTextAreaElement>>('textarea');

  value = '';

  get isEmpty(): boolean {
    return !this.value.trim();
  }

  send(): void {
    const text = this.value.trim();
    if (!text || this.disabled()) return;
    this.sendMessage.emit(text);
    this.value = '';
    this.adjustHeight();
  }

  onKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.send();
    }
  }

  adjustHeight(): void {
    const el = this.textareaRef()?.nativeElement;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 200)}px`;
  }
}
