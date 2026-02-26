import { Component } from '@angular/core';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { ChatService } from '../../core/chat.service';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [MatIconModule, MatButtonModule],
  templateUrl: './sidebar.component.html',
  styleUrl: './sidebar.component.scss'
})
export class SidebarComponent {
  constructor(public chat: ChatService) {}

  newChat(): void {
    this.chat.startNewChat();
  }

  selectSession(id: string): void {
    this.chat.selectSession(id);
  }

  clearHistory(): void {
    this.chat.clearHistory();
  }
}
